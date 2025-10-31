import pandas as pd
import numpy as np
from sklearn.datasets import fetch_california_housing
from scipy import stats

def load_and_prepare_data():
    """Загружает датасет, очищает его и преобразует в формат e-commerce."""
    
    #Загрузка датасета California Housing (используем как синтетические данные)
    housing = fetch_california_housing(as_frame=True)
    df = housing.frame
    
    #Добавление синтетических столбцов для имитации e-commerce
    #'Order_ID' - уникальный идентификатор заказа
    df['Order_ID'] = [f'ORD_{i:05d}' for i in range(len(df))]
    #'Customer_ID' - уникальный идентификатор клиента
    df['Customer_ID'] = pd.cut(df['MedInc'], bins=10, labels=[f'CUST_{i:02d}' for i in range(1, 11)])
    #'Order_Date' - дата заказа (синтетическая, в пределах 2 лет)
    start_date = pd.to_datetime('2023-01-01')
    end_date = pd.to_datetime('2024-12-31')
    df['Order_Date'] = pd.to_datetime(start_date + (end_date - start_date) * np.random.rand(len(df)))
    
    #Переименование столбцов для лучшей читабельности и понятности в контексте e-commerce
    new_column_names = {
        'MedInc': 'Avg_Customer_Spend', # Средние расходы клиента (в тысячах)
        'HouseAge': 'Product_Age_Days', # Возраст продукта в днях (синтетический)
        'AveRooms': 'Items_Per_Order',  # Количество товаров в заказе
        'AveBedrms': 'Returns_Count',    # Количество возвратов (синтетический)
        'Population': 'Customer_Base',   # Размер клиентской базы в районе
        'AveOccup': 'Order_Frequency',   # Частота заказов (синтетический)
        'Latitude': 'Store_Latitude',    # Широта магазина/склада
        'Longitude': 'Store_Longitude',  # Долгота магазина/склада
        'MedHouseVal': 'Total_Revenue'   # Общая выручка от заказа (в тысячах)
    }
    df.rename(columns=new_column_names, inplace=True)
    
    #Удаление некоторых оригинальных столбцов
    df.drop(columns=['Returns_Count', 'Customer_Base'], inplace=True) 
    
    # Убедимся, что Order_ID и Order_Date - первые столбцы
    cols = ['Order_ID', 'Customer_ID', 'Order_Date'] + [col for col in df.columns if col not in ['Order_ID', 'Customer_ID', 'Order_Date']]
    df = df[cols]
    
    return df

def clean_data(df):
    """Проверяет типы данных, удаляет дубликаты и пустые строки."""
    
    #Проверка и преобразование типов данных
    df['Order_Date'] = pd.to_datetime(df['Order_Date'])
    df['Avg_Customer_Spend'] = df['Avg_Customer_Spend'].astype(float)
    df['Total_Revenue'] = df['Total_Revenue'].astype(float)
    
    #Исключение дубликатов
    df.drop_duplicates(subset=['Order_ID'], inplace=True)
    
    #Исключение пустых строк
    df.dropna(inplace=True)
    
    #Проверка на нерелевантные (нулевые или отрицательные) значения
    df = df[(df['Avg_Customer_Spend'] > 0) & (df['Total_Revenue'] > 0)]
    
    return df

def detect_and_handle_outliers(df, column_name):
    """
    Алгоритм детекции выбросов: использует Z-score для определения выбросов.
    Выбросы заменяются медианным значением.
    """
    
    #Z-score
    z = np.abs(stats.zscore(df[column_name]))
    
    #пороговое значения (например, Z-score > 3)
    threshold = 3
    outlier_indices = np.where(z > threshold)
    
    #Замена выбросов медианой
    median_val = df[column_name].median()
    df.loc[df.index[outlier_indices], column_name] = median_val
    
    print(f"Обработано {len(outlier_indices[0])} выбросов в столбце '{column_name}'")
    
    return df

if __name__ == '__main__':
    df_raw = load_and_prepare_data()
    print("--- Исходный датафрейм ---")
    print(df_raw.info())
    
    df_cleaned = clean_data(df_raw.copy())
    print("\n--- Очищенный датафрейм ---")
    print(df_cleaned.info())
    
    # выбросы в ключевых метриках
    df_processed = detect_and_handle_outliers(df_cleaned.copy(), 'Avg_Customer_Spend')
    df_processed = detect_and_handle_outliers(df_processed, 'Total_Revenue')
    
    print("\n--- Финальный датафрейм ---")
    print(df_processed.info())
    
    df_processed.to_csv('ecommerce_data.csv', index=False)
    print("\nДанные сохранены в 'ecommerce_data.csv'")
