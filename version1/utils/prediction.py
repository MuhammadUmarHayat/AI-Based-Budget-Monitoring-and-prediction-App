import pandas as pd
import mysql.connector
from sklearn.linear_model import LinearRegression
import numpy as np

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="aibtdb"
    )

def load_transactions(email):
    db = get_db_connection()
    query = """
        SELECT tr_date, category, amount
        FROM transactions
        WHERE email = %s
    """
    df = pd.read_sql(query, db, params=[email])
    db.close()
    return df

def prepare_daily_data(df):
    df['tr_date'] = pd.to_datetime(df['tr_date'])

    daily = df.pivot_table(
        index='tr_date',
        columns='category',
        values='amount',
        aggfunc='sum',
        fill_value=0
    ).reset_index()

    daily['day_index'] = np.arange(len(daily))
    return daily

def predict_future(daily_df, days_ahead=7):
    predictions = {}

    for col in ['income', 'expense']:
        if col not in daily_df.columns:
            daily_df[col] = 0

        X = daily_df[['day_index']]
        y = daily_df[col]

        model = LinearRegression()
        model.fit(X, y)

        future_days = np.array(
            range(len(daily_df), len(daily_df) + days_ahead)
        ).reshape(-1, 1)

        predictions[col] = model.predict(future_days).round(2).tolist()

    return predictions
