-- Adds the review and flashcard-deck tables from the ERD.
-- BOOKINGS keeps slot_id as the source of start/end time: the ERD's
-- start_time/end_time are derived from the referenced slot, and
-- student_id/tutor_id map to learner_id/mentor_id used by the API.
ALTER TABLE bookings ADD COLUMN IF NOT EXISTS meet_link text;

CREATE TABLE IF NOT EXISTS reviews (
    id text PRIMARY KEY,
    booking_id text NOT NULL UNIQUE REFERENCES bookings(id) ON DELETE CASCADE,
    rating integer NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment text NOT NULL DEFAULT '' CHECK (char_length(comment) <= 2000),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS flashcard_decks (
    id text PRIMARY KEY,
    booking_id text NOT NULL UNIQUE REFERENCES bookings(id) ON DELETE CASCADE,
    student_id text NOT NULL REFERENCES users(id),
    cards jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(cards) = 'array'),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS flashcard_decks_student_id_idx ON flashcard_decks(student_id);

ALTER TABLE reviews ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS review_participants ON reviews;
CREATE POLICY review_participants ON reviews TO mentora_app
    USING (EXISTS (
        SELECT 1 FROM bookings b
        WHERE b.id = reviews.booking_id
          AND (b.learner_id = current_setting('mentora.user_id', true)
               OR b.mentor_id = current_setting('mentora.user_id', true))
    ))
    WITH CHECK (EXISTS (
        SELECT 1 FROM bookings b
        WHERE b.id = reviews.booking_id
          AND b.learner_id = current_setting('mentora.user_id', true)
    ));

ALTER TABLE flashcard_decks ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS flashcard_deck_participants ON flashcard_decks;
CREATE POLICY flashcard_deck_participants ON flashcard_decks TO mentora_app
    USING (EXISTS (
        SELECT 1 FROM bookings b
        WHERE b.id = flashcard_decks.booking_id
          AND (b.learner_id = current_setting('mentora.user_id', true)
               OR b.mentor_id = current_setting('mentora.user_id', true))
    ))
    WITH CHECK (student_id = current_setting('mentora.user_id', true)
                AND EXISTS (
        SELECT 1 FROM bookings b
        WHERE b.id = flashcard_decks.booking_id
          AND b.learner_id = current_setting('mentora.user_id', true)
    ));

GRANT SELECT, INSERT, UPDATE ON reviews, flashcard_decks TO mentora_app;
