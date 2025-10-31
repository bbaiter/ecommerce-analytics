import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DATA_FILE = 'ecommerce_data.csv'
INIT_SQL_FILE = 'init_db.sql'

def setup_database():
    """Подключается к БД, создает таблицу и загружает данные."""
    conn = None
    try:
        #подключение к БД
        print(f"Подключение к базе данных '{DB_NAME}'...")
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT
        )
        conn.autocommit = True
        cursor = conn.cursor()

        print(f"Создание таблицы из файла '{INIT_SQL_FILE}'...")
        with open(INIT_SQL_FILE, 'r') as f:
            sql_script = f.read()
            cursor.execute(sql_script)
        print("Таблица 'ecommerce_orders' успешно создана/обновлена.")

        print("Очистка таблицы перед загрузкой...")
        cursor.execute("TRUNCATE TABLE ecommerce_orders RESTART IDENTITY;")

        print(f"Загрузка данных из '{DATA_FILE}'...")
        with open(DATA_FILE, 'r') as f:
            #пропускаем заголовок
            next(f) 
            cursor.copy_from(
                f,
                'ecommerce_orders',
                sep=',',
                columns=('order_id', 'customer_id', 'order_date', 'avg_customer_spend', 
                         'product_age_days', 'items_per_order', 'order_frequency', 
                         'store_latitude', 'store_longitude', 'total_revenue')
            )
        
        print("Данные успешно загружены.")
        cursor.execute("SELECT COUNT(*) FROM ecommerce_orders;")
        count = cursor.fetchone()[0]
        print(f"Общее количество записей в таблице: {count}")

    except Exception as e:
        print(f"Ошибка при работе с базой данных: {e}")
        print("Убедитесь, что PostgreSQL запущен, база данных и пользователь существуют, а параметры в .env верны.")
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    setup_database()
