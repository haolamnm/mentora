-- 003: shared data-foundation schema — identity status, multi-role users, provider
-- identity mapping, subject/level/area catalogues with aliases, and import audit.
-- Additive and idempotent. The existing users.role column stays until consumers
-- migrate to user_roles (dropped in a later migration).

ALTER TABLE users ADD COLUMN IF NOT EXISTS status text NOT NULL DEFAULT 'active';
ALTER TABLE users DROP CONSTRAINT IF EXISTS users_status_check;
ALTER TABLE users ADD CONSTRAINT users_status_check CHECK (status IN ('active','suspended','deleted'));

CREATE TABLE IF NOT EXISTS user_roles (
 user_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 role text NOT NULL CHECK (role IN ('learner','mentor','admin')),
 created_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY (user_id, role)
);
INSERT INTO user_roles(user_id, role) SELECT id, role FROM users ON CONFLICT DO NOTHING;

CREATE TABLE IF NOT EXISTS auth_identities (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 user_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 provider text NOT NULL CHECK (length(trim(provider)) > 0),
 provider_subject text NOT NULL CHECK (length(trim(provider_subject)) > 0),
 created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE (provider, provider_subject)
);

CREATE TABLE IF NOT EXISTS subjects (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 name text NOT NULL UNIQUE CHECK (length(trim(name)) > 0),
 created_at timestamptz NOT NULL DEFAULT now(),
 updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS teaching_levels (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 name text NOT NULL UNIQUE CHECK (length(trim(name)) > 0),
 category text NOT NULL CHECK (category IN ('grade','preschool','exam_prep','special')),
 created_at timestamptz NOT NULL DEFAULT now(),
 updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS areas (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 name text NOT NULL CHECK (length(trim(name)) > 0),
 parent_id uuid REFERENCES areas(id),
 created_at timestamptz NOT NULL DEFAULT now(),
 updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX IF NOT EXISTS areas_root_name_unique ON areas (lower(name)) WHERE parent_id IS NULL;
CREATE UNIQUE INDEX IF NOT EXISTS areas_child_name_unique ON areas (parent_id, lower(name)) WHERE parent_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS subject_aliases (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 subject_id uuid NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
 label text NOT NULL,
 normalized text NOT NULL UNIQUE,
 source text,
 created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS level_aliases (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 level_id uuid NOT NULL REFERENCES teaching_levels(id) ON DELETE CASCADE,
 label text NOT NULL,
 normalized text NOT NULL UNIQUE,
 source text,
 created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS area_aliases (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 area_id uuid NOT NULL REFERENCES areas(id) ON DELETE CASCADE,
 label text NOT NULL,
 normalized text NOT NULL UNIQUE,
 source text,
 created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS import_batches (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 source text NOT NULL,
 file_checksum text NOT NULL,
 state text NOT NULL CHECK (state IN ('running','completed','partial','failed','rolled_back')),
 input_count integer NOT NULL DEFAULT 0,
 inserted_count integer NOT NULL DEFAULT 0,
 updated_count integer NOT NULL DEFAULT 0,
 rejected_count integer NOT NULL DEFAULT 0,
 issue_count integer NOT NULL DEFAULT 0,
 operator text,
 started_at timestamptz NOT NULL DEFAULT now(),
 finished_at timestamptz
);

CREATE TABLE IF NOT EXISTS import_issues (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 batch_id uuid NOT NULL REFERENCES import_batches(id) ON DELETE CASCADE,
 row_number integer,
 entity text NOT NULL,
 field text NOT NULL,
 code text NOT NULL,
 raw_label text,
 created_at timestamptz NOT NULL DEFAULT now()
);

-- Role membership helper usable inside RLS policies. SECURITY DEFINER with a
-- fixed search_path so the transaction-local actor setting is the only input.
CREATE OR REPLACE FUNCTION mentora_has_role(role_name text) RETURNS boolean
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,public AS $$
 SELECT EXISTS(SELECT 1 FROM public.user_roles r
   WHERE r.user_id=current_setting('mentora.user_id', true) AND r.role=role_name)
$$;
REVOKE ALL ON FUNCTION mentora_has_role(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION mentora_has_role(text) TO mentora_app;

-- Replace the mentor-profile write policy so mentor authorization reads
-- user_roles instead of the transitional users.role column.
DROP POLICY IF EXISTS mentor_profile_write ON mentor_profiles;
CREATE POLICY mentor_profile_write ON mentor_profiles FOR ALL TO mentora_app
 USING (user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))
 WITH CHECK (
  (user_id=current_setting('mentora.user_id',true) AND mentora_has_role('mentor'))
  OR mentora_has_role('admin')
 );

-- Reference catalogues are public lookup data for the restricted app role.
GRANT SELECT ON subjects, teaching_levels, areas, subject_aliases, level_aliases, area_aliases TO mentora_app;

-- Approved starter taxonomy. Aliases carry the diacritic-folded label used by
-- the importer; administrators add more aliases instead of guessing in code.
INSERT INTO subjects(name) VALUES
 ('Toán'),('Lý'),('Hóa'),('Tiếng Anh'),('Văn'),('Tiếng Việt'),('Sinh'),
 ('Khoa Học Tự Nhiên'),('Khoa Học'),('Báo Bài'),('Sử'),('Địa'),('Tin Học'),
 ('IELTS'),('Tiếng Trung'),('Tiếng Nhật'),('Tiếng Hàn'),('Tiếng Pháp'),('Vẽ'),
 ('Kỹ Năng Sống'),('Rèn Chữ Đẹp'),('Anh Văn Giao Tiếp'),('Anh Văn TOEIC'),
 ('Anh Văn TOEFL'),('Anh Văn Tích Hợp'),('Tiếng Việt Cho Người Nước Ngoài'),
 ('Các Môn Khác'),('Đàn Guitar'),('Đàn Piano')
 ON CONFLICT (name) DO NOTHING;

INSERT INTO subject_aliases(subject_id,label,normalized)
SELECT s.id,a.label,a.normalized
FROM (VALUES
 ('Toán','Toán','toan'),
 ('Lý','Lý','ly'),
 ('Lý','Vật Lý','vat ly'),
 ('Hóa','Hóa','hoa'),
 ('Tiếng Anh','Tiếng Anh','tieng anh'),
 ('Tiếng Anh','Anh Văn','anh van'),
 ('Văn','Văn','van'),
 ('Văn','Ngữ Văn','ngu van'),
 ('Tiếng Việt','Tiếng Việt','tieng viet'),
 ('Sinh','Sinh','sinh'),
 ('Sinh','Sinh Học','sinh hoc'),
 ('Khoa Học Tự Nhiên','Khoa Học Tự Nhiên','khoa hoc tu nhien'),
 ('Khoa Học','Khoa Học','khoa hoc'),
 ('Báo Bài','Báo Bài','bao bai'),
 ('Sử','Sử','su'),
 ('Sử','Lịch Sử','lich su'),
 ('Địa','Địa','đia'),
 ('Địa','Địa Lý','đia ly'),
 ('Tin Học','Tin Học','tin hoc'),
 ('IELTS','IELTS','ielts'),
 ('IELTS','Anh Văn IELTS','anh van ielts'),
 ('Tiếng Trung','Tiếng Trung','tieng trung'),
 ('Tiếng Trung','Tiếng Hoa','tieng hoa'),
 ('Tiếng Nhật','Tiếng Nhật','tieng nhat'),
 ('Tiếng Hàn','Tiếng Hàn','tieng han'),
 ('Tiếng Pháp','Tiếng Pháp','tieng phap'),
 ('Vẽ','Vẽ','ve'),
 ('Kỹ Năng Sống','Kỹ Năng Sống','ky nang song'),
 ('Rèn Chữ Đẹp','Rèn chữ đẹp','ren chu đep'),
 ('Anh Văn Giao Tiếp','Anh văn giao tiếp','anh van giao tiep'),
 ('Anh Văn TOEIC','Anh Văn TOEIC','anh van toeic'),
 ('Anh Văn TOEFL','Anh Văn TOEFL','anh van toefl'),
 ('Anh Văn Tích Hợp','Anh Văn Tích Hợp','anh van tich hop'),
 ('Tiếng Việt Cho Người Nước Ngoài','Tiếng Việt người nước ngoài','tieng viet nguoi nuoc ngoai'),
 ('Các Môn Khác','Các môn khác','cac mon khac'),
 ('Đàn Guitar','Đàn guitar','đan guitar'),
 ('Đàn Piano','Đàn piano','đan piano')
) AS a(subject,label,normalized)
JOIN subjects s ON s.name=a.subject
ON CONFLICT (normalized) DO NOTHING;

INSERT INTO teaching_levels(name,category) VALUES
 ('Lớp 1','grade'),('Lớp 2','grade'),('Lớp 3','grade'),('Lớp 4','grade'),
 ('Lớp 5','grade'),('Lớp 6','grade'),('Lớp 7','grade'),('Lớp 8','grade'),
 ('Lớp 9','grade'),('Lớp 10','grade'),('Lớp 11','grade'),('Lớp 12','grade'),
 ('Lớp lá','preschool'),('Mầm non','preschool'),
 ('Ôn Thi Đại Học','exam_prep'),('Luyện thi đại học','exam_prep'),
 ('Luyện thi chứng chỉ','exam_prep'),('Luyện thi trường chuyên','exam_prep'),
 ('Luyện thi Trần Đại Nghĩa','exam_prep'),('Luyện thi năng khiếu','exam_prep'),
 ('Ngoại ngữ','special'),('Dạy bằng tiếng Anh','special'),
 ('Dạy song ngữ','special'),('Lớp khác','special'),('Năng khiếu','special'),
 ('Hệ Đại học','special'),('Dạy trẻ tự kỷ','special')
 ON CONFLICT (name) DO NOTHING;

INSERT INTO level_aliases(level_id,label,normalized)
SELECT lv.id,l.name,l.normalized
FROM (VALUES
 ('Lớp 1','lop 1'),('Lớp 2','lop 2'),('Lớp 3','lop 3'),('Lớp 4','lop 4'),
 ('Lớp 5','lop 5'),('Lớp 6','lop 6'),('Lớp 7','lop 7'),('Lớp 8','lop 8'),
 ('Lớp 9','lop 9'),('Lớp 10','lop 10'),('Lớp 11','lop 11'),('Lớp 12','lop 12'),
 ('Lớp lá','lop la'),('Mầm non','mam non'),
 ('Ôn Thi Đại Học','on thi đai hoc'),('Luyện thi đại học','luyen thi đai hoc'),
 ('Luyện thi chứng chỉ','luyen thi chung chi'),
 ('Luyện thi trường chuyên','luyen thi truong chuyen'),
 ('Luyện thi Trần Đại Nghĩa','luyen thi tran đai nghia'),
 ('Luyện thi năng khiếu','luyen thi nang khieu'),
 ('Ngoại ngữ','ngoai ngu'),('Dạy bằng tiếng Anh','day bang tieng anh'),
 ('Dạy song ngữ','day song ngu'),('Lớp khác','lop khac'),('Năng khiếu','nang khieu'),
 ('Hệ Đại học','he đai hoc'),('Dạy trẻ tự kỷ','day tre tu ky')
) AS l(name,normalized)
JOIN teaching_levels lv ON lv.name=l.name
ON CONFLICT (normalized) DO NOTHING;

INSERT INTO areas(name,parent_id)
SELECT v.name,NULL
FROM (VALUES ('TP. Hồ Chí Minh'),('Hà Nội'),('Đà Nẵng'),('Cần Thơ')) AS v(name)
WHERE NOT EXISTS (
 SELECT 1 FROM areas a WHERE a.parent_id IS NULL AND lower(a.name)=lower(v.name)
);

INSERT INTO areas(name,parent_id)
SELECT d.name,c.id
FROM (VALUES
 ('TP. Hồ Chí Minh','Quận 1'),('TP. Hồ Chí Minh','Quận 2'),
 ('TP. Hồ Chí Minh','Quận 3'),('TP. Hồ Chí Minh','Quận 4'),
 ('TP. Hồ Chí Minh','Quận 5'),('TP. Hồ Chí Minh','Quận 6'),
 ('TP. Hồ Chí Minh','Quận 7'),('TP. Hồ Chí Minh','Quận 8'),
 ('TP. Hồ Chí Minh','Quận 9'),('TP. Hồ Chí Minh','Quận 10'),
 ('TP. Hồ Chí Minh','Quận 11'),('TP. Hồ Chí Minh','Quận 12'),
 ('TP. Hồ Chí Minh','Quận Bình Thạnh'),('TP. Hồ Chí Minh','Quận Bình Tân'),
 ('TP. Hồ Chí Minh','Quận Gò Vấp'),('TP. Hồ Chí Minh','Quận Phú Nhuận'),
 ('TP. Hồ Chí Minh','Quận Tân Bình'),('TP. Hồ Chí Minh','Quận Tân Phú'),
 ('TP. Hồ Chí Minh','Quận Thủ Đức'),('TP. Hồ Chí Minh','Huyện Bình Chánh'),
 ('TP. Hồ Chí Minh','Huyện Hóc Môn'),('TP. Hồ Chí Minh','Huyện Nhà Bè'),
 ('Hà Nội','Quận Thanh Xuân'),('Hà Nội','Quận Cầu Giấy'),('Hà Nội','Quận Hà Đông'),
 ('Đà Nẵng','Quận Liên Chiểu'),('Đà Nẵng','Quận Thanh Khê'),
 ('Đà Nẵng','Quận Hải Châu'),('Đà Nẵng','Quận Ngũ Hành Sơn'),
 ('Cần Thơ','Quận Ninh Kiều')
) AS d(city,name)
JOIN areas c ON c.parent_id IS NULL AND c.name=d.city
WHERE NOT EXISTS (SELECT 1 FROM areas x WHERE x.parent_id=c.id AND x.name=d.name)
 ON CONFLICT DO NOTHING;

INSERT INTO area_aliases(area_id,label,normalized)
SELECT ar.id,ar.name,x.normalized
FROM (VALUES
 ('TP. Hồ Chí Minh','tp. ho chi minh'),('TP. Hồ Chí Minh','tphcm'),
 ('TP. Hồ Chí Minh','tp.hcm'),('TP. Hồ Chí Minh','ho chi minh'),
 ('Quận 1','quan 1'),('Quận 2','quan 2'),
 ('Quận 3','quan 3'),('Quận 4','quan 4'),('Quận 5','quan 5'),('Quận 6','quan 6'),
 ('Quận 7','quan 7'),('Quận 8','quan 8'),('Quận 9','quan 9'),('Quận 10','quan 10'),
 ('Quận 11','quan 11'),('Quận 12','quan 12'),
 ('Quận Bình Thạnh','quan binh thanh'),('Quận Bình Tân','quan binh tan'),
 ('Quận Gò Vấp','quan go vap'),('Quận Phú Nhuận','quan phu nhuan'),
 ('Quận Tân Bình','quan tan binh'),('Quận Tân Phú','quan tan phu'),
 ('Quận Thủ Đức','quan thu đuc'),('Huyện Bình Chánh','huyen binh chanh'),
 ('Huyện Hóc Môn','huyen hoc mon'),('Huyện Nhà Bè','huyen nha be'),
 ('Hà Nội','ha noi'),('Quận Thanh Xuân','quan thanh xuan'),
 ('Quận Cầu Giấy','quan cau giay'),('Quận Hà Đông','quan ha đong'),
 ('Quận Hà Đông','ha đong'),
 ('Đà Nẵng','đa nang'),('Quận Liên Chiểu','quan lien chieu'),
 ('Quận Thanh Khê','quan thanh khe'),('Quận Hải Châu','quan hai chau'),
 ('Quận Ngũ Hành Sơn','quan ngu hanh son'),
 ('Cần Thơ','can tho'),('Quận Ninh Kiều','quan ninh kieu')
) AS x(label,normalized)
JOIN areas ar ON ar.name=x.label
ON CONFLICT (normalized) DO NOTHING;
GRANT SELECT, INSERT, UPDATE ON import_batches, import_issues TO mentora_app;
