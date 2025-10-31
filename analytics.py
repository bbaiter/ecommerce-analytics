import psycopg2
from dotenv import load_dotenv
import os
import pandas as pd
import matplotlib.pyplot as plt
import io
import textwrap

load_dotenv()

#Конфигурация БД
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")

def get_db_connection():
    """Устанавливает соединение с базой данных PostgreSQL."""
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT
        )
        return conn
    except Exception as e:
        print(f"Ошибка подключения к БД: {e}")
        return None

def calculate_business_metrics():
    conn = get_db_connection()
    if not conn:
        return "Ошибка: Не удалось подключиться к базе данных."

    # SQL-запрос для расчета метрик:
    # 1. Total Revenue (Общая выручка)
    # 2. Average Order Value (AOV) - Средний чек
    # 3. Number of Unique Customers (Количество уникальных клиентов)
    # 4. Average Customer Spend (Средние расходы клиента)
    # 5. Total Orders (Общее количество заказов)
    sql_query = """
    SELECT
        SUM(total_revenue) AS total_revenue,
        AVG(total_revenue) AS average_order_value,
        COUNT(DISTINCT customer_id) AS unique_customers_count,
        AVG(avg_customer_spend) AS average_customer_spend,
        COUNT(order_id) AS total_orders
    FROM
        ecommerce_orders;
    """
    
    try:
        df = pd.read_sql(sql_query, conn)
        
        #Форматирование вывода
        metrics = df.iloc[0]
        report = textwrap.dedent(f"""
        --- Ключевые Бизнес-Метрики (E-commerce) ---
        Общая Выручка (Total Revenue): {metrics['total_revenue']:.2f} тыс. у.е.
        Средний Чек (AOV): {metrics['average_order_value']:.2f} тыс. у.е.
        Кол-во Уникальных Клиентов: {int(metrics['unique_customers_count'])}
        Средние Расходы Клиента: {metrics['average_customer_spend']:.2f} тыс. у.е.
        Общее Кол-во Заказов: {int(metrics['total_orders'])}
        """)
        return report
        
    except Exception as e:
        return f"Ошибка при расчете метрик: {e}"
    finally:
        conn.close()

def generate_revenue_by_month_chart():
    """Генерирует график "Выручка по месяцам" и сохраняет его в байты."""
    conn = get_db_connection()
    if not conn:
        return None

    #SQL-запрос для получения месячной выручки
    sql_query = """
    SELECT
        DATE_TRUNC('month', order_date) AS order_month,
        SUM(total_revenue) AS monthly_revenue
    FROM
        ecommerce_orders
    GROUP BY
        order_month
    ORDER BY
        order_month;
    """
    
    try:
        df = pd.read_sql(sql_query, conn)
        
        #Визуализация
        plt.figure(figsize=(10, 6))
        plt.plot(df['order_month'], df['monthly_revenue'], marker='o', linestyle='-', color='skyblue')
        plt.title('Выручка по месяцам', fontsize=14)
        plt.xlabel('Месяц', fontsize=12)
        plt.ylabel('Выручка (тыс. у.е.)', fontsize=12)
        plt.grid(True, linestyle='--', alpha=0.6)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        #Сохранение графика в байтовый буфер, нужно для вывода в бот
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        plt.close()
        
        return buf.getvalue()
        
    except Exception as e:
        print(f"Ошибка при генерации графика: {e}")
        return None
    finally:
        conn.close()

def execute_sql_query(sql_query):
    """Выполняет произвольный SQL-запрос (только SELECT) и возвращает результат."""
    conn = get_db_connection()
    if not conn:
        return "Ошибка: Не удалось подключиться к базе данных."
    
    #Защита от не-SELECT запросов
    if not sql_query.strip().upper().startswith("SELECT"):
        return "Разрешены только запросы SELECT."

    try:
        df = pd.read_sql(sql_query, conn)
        
        if df.empty:
            return "Запрос выполнен успешно, но результат пуст."
        
        output = df.head(10).to_string(index=False, max_colwidth=20)
        
        if len(output) > 4000:
            output = output[:4000] + "\n\n... (вывод обрезан)"

        return f"Результат выполнения SQL-запроса (первые 10 строк):\n\n{output}"
        
    except Exception as e:
        return f"Ошибка выполнения SQL-запроса:\n{e}"
    finally:
        conn.close()

def generate_simple_report():
    """Генерирует простой отчет в формате Markdown."""
    metrics_report = calculate_business_metrics()
    
    report = textwrap.dedent(f"""
    # Аналитический Отчет по E-commerce Продажам

    ## 1. Обзор Ключевых Метрик

    {metrics_report}

    ## 2. Анализ Распределения Выручки

    Для более глубокого понимания динамики продаж, мы проанализировали распределение выручки.
    График "Выручка по месяцам" показывает сезонность и общие тренды.

    *Примечание: График прилагается отдельно.*

    ## 3. Выводы и Рекомендации (Синтетические)

    1. **AOV (Средний Чек):** Значение AOV показывает, что клиенты в среднем тратят X тыс. у.е. за заказ. Рекомендуется внедрить программы лояльности для стимулирования более крупных покупок.
    2. **Динамика Выручки:** Если на графике наблюдается спад, необходимо проанализировать маркетинговые кампании и наличие товаров на складе в этот период.
    3. **Клиентская База:** Количество уникальных клиентов (Y) является хорошим показателем роста. Стоит сфокусироваться на удержании этих клиентов.

    ---
    *Отчет сгенерирован автоматически.*
    """)
    
    #Возвращаем отчет в виде байтов, чтобы его можно было отправить как файл
    return report.encode('utf-8')

if __name__ == '__main__':
    print(calculate_business_metrics())
    
    sample_sql = "SELECT customer_id, AVG(total_revenue) as avg_rev FROM ecommerce_orders GROUP BY customer_id ORDER BY avg_rev DESC LIMIT 5;"
    print("\n" + execute_sql_query(sample_sql))
    
