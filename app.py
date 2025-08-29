from flask import Flask, render_template, request, redirect, jsonify
import psycopg2
from datetime import datetime

app = Flask(__name__)

# Connect to PostgreSQL
conn = psycopg2.connect(
    dbname="expense_tracker",
    user="adi",
    password="mypassword",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()

# Create table if not exists
cursor.execute('''
CREATE TABLE IF NOT EXISTS expenses (
    id SERIAL PRIMARY KEY,
    amount NUMERIC NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')
conn.commit()

# Helper to get unique categories
def get_categories():
    cursor.execute("SELECT DISTINCT category FROM expenses")
    rows = cursor.fetchall()
    return [row[0] for row in rows]

# Start (landing) page
@app.route("/start")
def start():
    return render_template("start.html")

# Redirect root to start page
@app.route("/")
def home_redirect():
    return redirect("/start")

# Main tracker page
@app.route("/tracker")
def home():
    cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
    expenses = cursor.fetchall()

    # Monthly summary
    cursor.execute('''
        SELECT category, SUM(amount)
        FROM expenses
        WHERE DATE_TRUNC('month', date) = DATE_TRUNC('month', CURRENT_DATE)
        GROUP BY category
    ''')
    summary = cursor.fetchall()

    categories = get_categories()
    return render_template("index.html", expenses=expenses, summary=summary, categories=categories)

# Add expense
@app.route("/add", methods=["POST"])
def add():
    amount = float(request.form["amount"].replace(",", ""))
    category_input = request.form.get("category")          # dropdown
    new_category = request.form.get("category_new")        # text input
    category = new_category.strip() if new_category.strip() else category_input

    description = request.form.get("description")
    date_input = request.form.get("date")
    date = datetime.strptime(date_input, "%Y-%m-%d") if date_input else datetime.now()

    cursor.execute(
        "INSERT INTO expenses (amount, category, description, date) VALUES (%s, %s, %s, %s)",
        (amount, category, description, date)
    )
    conn.commit()
    return redirect("/tracker")

# Delete expense
@app.route("/delete/<int:expense_id>")
def delete(expense_id):
    cursor.execute("DELETE FROM expenses WHERE id=%s", (expense_id,))
    conn.commit()
    return redirect("/tracker")

# Chart data
@app.route("/chart-data")
def chart_data():
    cursor.execute('''
        SELECT category, SUM(amount)
        FROM expenses
        GROUP BY category
    ''')
    data = cursor.fetchall()
    categories = [row[0] for row in data]
    totals = [float(row[1]) for row in data]
    return jsonify({"categories": categories, "totals": totals})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
