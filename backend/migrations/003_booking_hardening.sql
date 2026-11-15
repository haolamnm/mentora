-- Reliable indexes for session, slot and participant lookups.
CREATE INDEX IF NOT EXISTS sessions_user_id_idx ON sessions(user_id);
CREATE INDEX IF NOT EXISTS sessions_expires_at_idx ON sessions(expires_at);
CREATE INDEX IF NOT EXISTS slots_mentor_starts_at_idx ON slots(mentor_id, starts_at);
CREATE INDEX IF NOT EXISTS bookings_learner_id_idx ON bookings(learner_id);
CREATE INDEX IF NOT EXISTS bookings_mentor_id_idx ON bookings(mentor_id);

-- A learner may not hold two confirmed sessions at the same time, even when the
-- sessions belong to different mentors. The advisory lock serialises competing
-- confirmations for the same learner before the overlap check runs.
CREATE OR REPLACE FUNCTION mentora_reject_learner_overlap() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    new_range tstzrange;
BEGIN
    IF NEW.status <> 'confirmed' THEN
        RETURN NEW;
    END IF;
    PERFORM pg_advisory_xact_lock(hashtext('mentora-learner:' || NEW.learner_id));
    SELECT tstzrange(s.starts_at, s.ends_at, '[)') INTO new_range
    FROM slots s WHERE s.id = NEW.slot_id;
    IF new_range IS NULL THEN
        RETURN NEW;
    END IF;
    IF EXISTS (
        SELECT 1
        FROM bookings b
        JOIN slots s ON s.id = b.slot_id
        WHERE b.learner_id = NEW.learner_id
          AND b.status = 'confirmed'
          AND b.id <> NEW.id
          AND tstzrange(s.starts_at, s.ends_at, '[)') && new_range
    ) THEN
        RAISE EXCEPTION 'learner already has an overlapping confirmed booking'
            USING ERRCODE = '23P01';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS reject_learner_overlap ON bookings;
CREATE TRIGGER reject_learner_overlap
BEFORE INSERT OR UPDATE OF status, slot_id, learner_id ON bookings
FOR EACH ROW EXECUTE FUNCTION mentora_reject_learner_overlap();
