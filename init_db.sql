-- Файл: init_db.sql

-- Создание таблицы для хранения данных о заказах
CREATE TABLE IF NOT EXISTS ecommerce_orders (
    order_id VARCHAR(10) PRIMARY KEY,
    customer_id VARCHAR(10),
    order_date DATE NOT NULL,
    avg_customer_spend NUMERIC(10, 4) NOT NULL,
    product_age_days NUMERIC(10, 4),
    items_per_order NUMERIC(10, 4),
    order_frequency NUMERIC(10, 4),
    store_latitude NUMERIC(10, 6),
    store_longitude NUMERIC(10, 6),
    total_revenue NUMERIC(10, 4) NOT NULL
);

-- Создание индексов для ускорения запросов
CREATE INDEX IF NOT EXISTS idx_customer_id ON ecommerce_orders (customer_id);
CREATE INDEX IF NOT EXISTS idx_order_date ON ecommerce_orders (order_date);

-- Примечание: Для выполнения этого скрипта, пользователь должен иметь права CREATE TABLE.
-- Для загрузки данных используйте скрипт db_setup.py, который использует COPY FROM.
