-- 1) Усі завдання певного користувача (за user_id)
SELECT * FROM tasks WHERE user_id = 1;

-- 2) Завдання за статусом 'new' (через підзапит)
SELECT t.*
FROM tasks t
WHERE t.status_id = (SELECT id FROM status WHERE name = 'new');

-- 3) Оновити статус конкретного завдання (id = 42) на 'in progress'
UPDATE tasks
SET status_id = (SELECT id FROM status WHERE name = 'in progress')
WHERE id = 42;

-- 4) Користувачі без жодного завдання
SELECT u.*
FROM users u
LEFT JOIN tasks t ON t.user_id = u.id
WHERE t.id IS NULL;

-- 5) Додати нове завдання користувачу (user_id = 1) зі статусом 'new'
INSERT INTO tasks (title, description, status_id, user_id)
VALUES ('New task', 'Created from SQL', (SELECT id FROM status WHERE name = 'new'), 1);

-- 6) Усі незавершені завдання (статус != 'completed')
SELECT t.*
FROM tasks t
WHERE t.status_id <> (SELECT id FROM status WHERE name = 'completed');

-- 7) Видалити завдання за id
DELETE FROM tasks WHERE id = 42;

-- 8) Знайти користувачів за шаблоном e-mail
SELECT * FROM users WHERE email ILIKE '%@gmail.com%';

-- 9) Оновити ім’я користувача
UPDATE users SET fullname = 'Updated Name' WHERE id = 1;

-- 10) Кількість завдань для кожного статусу
SELECT s.name, COUNT(t.id) AS task_count
FROM status s
LEFT JOIN tasks t ON t.status_id = s.id
GROUP BY s.name
ORDER BY s.name;

-- 11) Завдання користувачів з певним доменом e-mail
SELECT t.*
FROM tasks t
JOIN users u ON u.id = t.user_id
WHERE u.email ILIKE '%@example.com';

-- 12) Завдання без опису
SELECT * FROM tasks WHERE description IS NULL OR description = '';

-- 13) Користувачі та їхні завдання зі статусом 'in progress'
SELECT u.fullname, t.id AS task_id, t.title
FROM tasks t
JOIN users u  ON u.id  = t.user_id
JOIN status s ON s.id  = t.status_id
WHERE s.name = 'in progress';

-- 14) Користувачі та кількість їхніх завдань
SELECT u.id, u.fullname, COUNT(t.id) AS task_count
FROM users u
LEFT JOIN tasks t ON t.user_id = u.id
GROUP BY u.id, u.fullname
ORDER BY task_count DESC, u.fullname;
