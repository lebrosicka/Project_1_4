-- Копия витрины формы 101 для импорта из CSV 
-- Структура совпадает с "DM"."DM_F101_ROUND_F

CREATE SCHEMA IF NOT EXISTS "DM";

CREATE TABLE IF NOT EXISTS "DM"."DM_F101_ROUND_F_V2" (LIKE "DM"."DM_F101_ROUND_F" INCLUDING ALL);
