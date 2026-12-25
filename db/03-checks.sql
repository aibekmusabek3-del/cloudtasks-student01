BEGIN;

DO $$
DECLARE
    uid INTEGER;
    violated TEXT;
BEGIN
    SELECT id INTO STRICT uid
    FROM users
    WHERE email = 'student01@example.invalid';

    BEGIN
        INSERT INTO users(name, email)
        VALUES ('Duplicate', 'student01@example.invalid');
        RAISE EXCEPTION 'Duplicate email was accepted';
    EXCEPTION WHEN unique_violation THEN
        GET STACKED DIAGNOSTICS violated = CONSTRAINT_NAME;
        IF violated <> 'users_email_key' THEN RAISE; END IF;
        RAISE NOTICE 'PASS: duplicate email (%)', violated;
    END;

    BEGIN
        INSERT INTO tasks(title, owner_id)
        VALUES ('Invalid owner', -1);
        RAISE EXCEPTION 'Unknown owner was accepted';
    EXCEPTION WHEN foreign_key_violation THEN
        GET STACKED DIAGNOSTICS violated = CONSTRAINT_NAME;
        IF violated <> 'tasks_owner_fk' THEN RAISE; END IF;
        RAISE NOTICE 'PASS: unknown owner (%)', violated;
    END;

    BEGIN
        INSERT INTO tasks(title, status, owner_id)
        VALUES ('Invalid status', 'finished', uid);
        RAISE EXCEPTION 'Invalid status was accepted';
    EXCEPTION WHEN check_violation THEN
        GET STACKED DIAGNOSTICS violated = CONSTRAINT_NAME;
        IF violated <> 'tasks_status_check' THEN RAISE; END IF;
        RAISE NOTICE 'PASS: invalid status (%)', violated;
    END;

    BEGIN
        INSERT INTO tasks(title, owner_id)
        VALUES ('   ', uid);
        RAISE EXCEPTION 'Blank title was accepted';
    EXCEPTION WHEN check_violation THEN
        GET STACKED DIAGNOSTICS violated = CONSTRAINT_NAME;
        IF violated <> 'tasks_title_check' THEN RAISE; END IF;
        RAISE NOTICE 'PASS: blank title (%)', violated;
    END;

    BEGIN
        DELETE FROM users WHERE id = uid;
        RAISE EXCEPTION 'Owner deletion was accepted';
    EXCEPTION WHEN foreign_key_violation THEN
        GET STACKED DIAGNOSTICS violated = CONSTRAINT_NAME;
        IF violated <> 'tasks_owner_fk' THEN RAISE; END IF;
        RAISE NOTICE 'PASS: owner deletion restricted (%)', violated;
    END;
END
$$;

ROLLBACK;

SELECT count(*) AS users_count FROM users;
SELECT count(*) AS tasks_count FROM tasks;
