CREATE DATABASE feedwise_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'feedwise_user'@'localhost' IDENTIFIED BY '[root]';
GRANT ALL PRIVILEGES ON feedwise_db.* TO 'feedwise_user'@'localhost';
FLUSH PRIVILEGES;

USE feedwise_db;

-- Run Django migrations before executing the sample data below:
-- python manage.py migrate

-- Sample users
-- admin username: admin
-- admin password: AdminPass123
-- regular username: demo_user
-- regular password: UserPass123
INSERT INTO users_user (
    password,
    last_login,
    is_superuser,
    username,
    first_name,
    last_name,
    email,
    is_staff,
    is_active,
    date_joined,
    role
) VALUES
(
    'pbkdf2_sha256$600000$AdkXzFJvpylznpuZZV56lr$2sneYXpJF4p41SKZnjctw4lTLZDVl3Kt+CABNzE5asQ=',
    NULL,
    1,
    'admin',
    'System',
    'Admin',
    'admin@feedwise.com',
    1,
    1,
    NOW(),
    'admin'
),
(
    'pbkdf2_sha256$600000$54I9EjX4lJIPEYhJ6VySYk$JIC7fDHZYEaLO9XJXwCtYYTjIOwr32aiTjTNAAKHqHo=',
    NULL,
    0,
    'demo_user',
    'Demo',
    'User',
    'demo@feedwise.com',
    0,
    1,
    NOW(),
    'user'
);

-- Sample feedback entries
INSERT INTO feedback_feedback (message, sentiment, polarity_score, timestamp, user_id) VALUES
('This platform is amazing and very easy to use!', 'Positive', 0.89, NOW(), 2),
('The dashboard is clean and the reports are helpful.', 'Positive', 0.76, NOW(), 2),
('The product arrived on Tuesday and setup was straightforward.', 'Neutral', 0.0, NOW(), NULL),
('The response time was slower than expected.', 'Negative', -0.42, NOW(), NULL),
('I had the worst experience with customer support.', 'Negative', -0.81, NOW(), 2);
