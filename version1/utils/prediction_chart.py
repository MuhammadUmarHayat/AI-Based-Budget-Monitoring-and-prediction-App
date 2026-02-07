import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="aibtdb"
    )

def generate_prediction_chart(email):
    db = get_db_connection()

    query = """
        SELECT tr_date, category, SUM(amount) as total
        FROM transactions
        WHERE email=%s
        GROUP BY tr_date, category
        ORDER BY tr_date
    """
    df = pd.read_sql(query, db, params=[email])
    db.close()

    # Prepare daily data
    df['tr_date'] = pd.to_datetime(df['tr_date'])
    pivot = df.pivot(index='tr_date', columns='category', values='total').fillna(0)
    pivot.reset_index(inplace=True)

    pivot['day_index'] = np.arange(len(pivot))

    future_days = 7
    future_index = np.arange(len(pivot), len(pivot) + future_days)

    predictions = {}

    for col in ['income', 'expense']:
        if col not in pivot.columns:
            pivot[col] = 0

        model = LinearRegression()
        model.fit(pivot[['day_index']], pivot[col])

        predictions[col] = model.predict(future_index.reshape(-1,1))

    # Plot
    plt.figure(figsize=(10,5))

    plt.plot(pivot['tr_date'], pivot['income'], marker='o', label='Actual Income')
    plt.plot(pivot['tr_date'], pivot['expense'], marker='o', label='Actual Expense')

    future_dates = pd.date_range(
        start=pivot['tr_date'].iloc[-1] + pd.Timedelta(days=1),
        periods=future_days
    )

    plt.plot(future_dates, predictions['income'], linestyle='--', label='Predicted Income')
    plt.plot(future_dates, predictions['expense'], linestyle='--', label='Predicted Expense')

    plt.xlabel('Date')
    plt.ylabel('Amount')
    plt.title('Income & Expense Prediction')
    plt.legend()
    plt.tight_layout()

    # Save chart
    path = 'static/prediction_chart.png'
    plt.savefig(path)
    plt.close()

    return path

def generate_category_prediction_chart(email):
    db = get_db_connection()

    query = """
        SELECT tr_date, category, SUM(amount) AS total
        FROM transactions
        WHERE email=%s
        GROUP BY tr_date, category
        ORDER BY tr_date
    """
    df = pd.read_sql(query, db, params=[email])
    db.close()

    df['tr_date'] = pd.to_datetime(df['tr_date'])

    pivot = df.pivot(index='tr_date', columns='category', values='total').fillna(0)
    pivot['day_index'] = np.arange(len(pivot))

    future_days = 7
    future_index = np.arange(len(pivot), len(pivot) + future_days)

    predicted_totals = {}

    for col in ['income', 'expense']:
        if col not in pivot.columns:
            pivot[col] = 0

        model = LinearRegression()
        model.fit(pivot[['day_index']], pivot[col])

        future_pred = model.predict(future_index.reshape(-1,1))
        predicted_totals[col] = future_pred.mean()

    # Plot category-wise bar chart
    plt.figure(figsize=(6,4))
    plt.bar(predicted_totals.keys(), predicted_totals.values())

    plt.title('Category-wise Financial Prediction')
    plt.ylabel('Predicted Amount')
    plt.xlabel('Category')
    plt.tight_layout()

    path = 'static/category_prediction_chart.png'
    plt.savefig(path)
    plt.close()

    return path
