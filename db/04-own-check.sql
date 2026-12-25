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
        INSERT INTO tasks(title, priority, owner_id)
        VALUES ('Invalid priority', 'urgent', uid);
        RAISE EXCEPTION 'Invalid priority was accepted';
    EXCEPTION WHEN check_violation THEN
        GET STACKED DIAGNOSTICS violated = CONSTRAINT_NAME;
        IF violated <> 'tasks_priority_check' THEN RAISE; END IF;
        RAISE NOTICE 'PASS: invalid priority urgent (%)', violated;
    END;
END
$$;

ROLLBACK;

SELECT t.id, t.title, t.status, t.priority, u.email AS owner
FROM tasks AS t
JOIN users AS u ON u.id = t.owner_id
WHERE t.status = 'in_progress'
ORDER BY t.id;
