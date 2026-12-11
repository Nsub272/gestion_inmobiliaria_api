-- Script de base de datos, usuario y permisos (MariaDB / MySQL).
-- Antes de ejecutarlo, reemplaza CAMBIAR_CONTRASENA por la contraseña real,
-- la misma que pondrás en DB_PASSWORD dentro de tu archivo .env.
-- No subas la contraseña real a GitHub.

CREATE DATABASE IF NOT EXISTS gestion_inmobiliaria_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'inmo_user'@'localhost' IDENTIFIED BY 'CAMBIAR_CONTRASENA';

-- Permisos sobre la base de datos del proyecto
GRANT ALL PRIVILEGES ON gestion_inmobiliaria_db.* TO 'inmo_user'@'localhost';

-- Permisos para la base de datos temporal que usa "python manage.py test"
GRANT ALL PRIVILEGES ON `test\_gestion\_inmobiliaria\_db`.* TO 'inmo_user'@'localhost';

FLUSH PRIVILEGES;