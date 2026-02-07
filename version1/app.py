from flask import Flask, request, jsonify
import spacy
import re
import mysql.connector
from datetime import date
from flask import Flask, render_template

app = Flask(__name__)
nlp = spacy.load("en_core_web_sm")

# DB Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="aibtdb"
)
cursor = db.cursor()

def extract_transactions(text):
    text = text.lower()
    text = re.sub(r'and(?=[a-z])', 'and ', text)  # fix "andspend"
    today = date.today()

    transactions = []

    # EXPENSE patterns
    expense_patterns = [
        r'(spend|spent|buy|bought|purchase|purchased)\s+(\d+)\s+(on|at)\s+([a-z\s]+)'
    ]

    # INCOME patterns
    income_patterns = [
        r'(earn|earned|get|income)\s+(\d+)\s+(from)\s+([a-z\s]+)'
    ]

    # Find expenses
    for pattern in expense_patterns:
        matches = re.findall(pattern, text)
        for m in matches:
            transactions.append({
                "category": "expense",
                "amount": int(m[1]),
                "detail": m[3].strip(),
                "date": today
            })

    # Find incomes
    for pattern in income_patterns:
        matches = re.findall(pattern, text)
        for m in matches:
            transactions.append({
                "category": "income",
                "amount": int(m[1]),
                "detail": m[3].strip(),
                "date": today
            })

    return transactions

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/add",  methods=['GET', 'POST'])
def add_transaction():
    if request.method == "GET":
        return render_template("add.html")
    data = request.json
    email = "hafizmohemmedumar@gmail.com"
    text = data["text"]

    transactions = extract_transactions(text)

    for t in transactions:
        cursor.execute("""
            INSERT INTO transactions (email, category, detail, amount, tr_date)
            VALUES (%s, %s, %s, %s, %s)
        """, (email, t["category"], t["detail"], t["amount"], t["date"]))
        db.commit()

    return jsonify(transactions)

@app.route("/transactions/<email>")
def show_transactions(email):
    cursor.execute("SELECT category, detail, amount, tr_date FROM transactions WHERE email=%s", (email,))
    rows = cursor.fetchall()

    result = []
    for r in rows:
        result.append({
            "category": r[0],
            "detail": r[1],
            "amount": r[2],
            "date": str(r[3])
        })
    return jsonify(result)
from flask import render_template, session
from utils.prediction import load_transactions, prepare_daily_data, predict_future

@app.route('/predict')
def predict():
    #email = session.get('email')
    email ="hafizmohemmedumar@gmail.com"

    df = load_transactions(email)
    daily_df = prepare_daily_data(df)
    result = predict_future(daily_df, days_ahead=7)

    return render_template(
        'predict.html',
        income_pred=result['income'],
        expense_pred=result['expense']
    )

from flask import jsonify, session
from utils.charts import daily_summary

@app.route('/chart-data')
def chart_data():
    email ="hafizmohemmedumar@gmail.com" #session.get('email')

    df = daily_summary(email)

    return jsonify({
        "dates": df['tr_date'].astype(str).tolist(),
        "income": df.get('income', []).tolist(),
        "expense": df.get('expense', []).tolist()
    })
from utils.prediction_chart import (
    generate_prediction_chart,
    generate_category_prediction_chart
)

@app.route('/prediction-dashboard')
def prediction_dashboard():
    email = "hafizmohemmedumar@gmail.com"

    time_chart = generate_prediction_chart(email)
    category_chart = generate_category_prediction_chart(email)

    return render_template(
        'prediction_dashboard.html',
        time_chart=time_chart,
        category_chart=category_chart
    )


if __name__ == "__main__":
    app.run(debug=True)
