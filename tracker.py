import psycopg2
from datetime import datetime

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

# ---------- FUNCTIONS ----------
def add_expense(amount, category, description="", date=None):
    if not date:
        date = datetime.now()
    cursor.execute(
        "INSERT INTO expenses (amount, category, description, date) VALUES (%s, %s, %s, %s)",
        (amount, category, description, date)
    )
    conn.commit()
    print("✅ Expense added!")

def view_expenses(category=None, start_date=None, end_date=None):
    query = "SELECT * FROM expenses WHERE 1=1"
    params = []
    if category:
        query += " AND category=%s"
        params.append(category)
    if start_date:
        query += " AND date >= %s"
        params.append(start_date)
    if end_date:
        query += " AND date <= %s"
        params.append(end_date)
    query += " ORDER BY date DESC"
    
    cursor.execute(query, tuple(params))
    rows = cursor.fetchall()
    print("\n--- Expenses ---")
    for row in rows:
        print(f"ID: {row[0]}, Amount: {row[1]}, Category: {row[2]}, Desc: {row[3]}, Date: {row[4]}")
        
def get_categories():
    cursor.execute("SELECT DISTINCT category FROM expenses")
    rows = cursor.fetchall()
    return [row[0] for row in rows]

def monthly_summary():
    cursor.execute('''
        SELECT category, SUM(amount)
        FROM expenses
        WHERE DATE_TRUNC('month', date) = DATE_TRUNC('month', CURRENT_DATE)
        GROUP BY category
    ''')
    rows = cursor.fetchall()
    print("\n--- Monthly Summary ---")
    for row in rows:
        print(f"Category: {row[0]}, Total: {row[1]}")

# ---------- MENU ----------
def menu():
    while True:
        print("\n==== Personal Expense Tracker ====")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. View Expenses by Category")
        print("4. View Expenses by Date Range")
        print("5. Monthly Summary")
        print("6. Exit")
        
        choice = input("Enter choice: ")
        
        if choice == "1":
            amt_input = input("Enter amount: ")
            amt = float(amt_input.replace(",", ""))  # remove commas
            cat = input("Enter category (Food, Travel, etc): ")
            desc = input("Enter description: ")
            date_input = input("Enter date (YYYY-MM-DD) or leave empty for today: ")
            date = datetime.strptime(date_input, "%Y-%m-%d") if date_input else None
            add_expense(amt, cat, desc, date)
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            categories = get_categories()
            if not categories:
                print("No categories found.")
                continue
            print("\nAvailable Categories:")
            for i, cat in enumerate(categories, start = 1):
                print(f"{i}. {cat}")
            cat_choice = input("Enter categrory name from the list: ")
            if cat_choice not in categories:
                print("Invalid category Selection.")
                continue
            view_expenses(category=cat_choice)
        elif choice == "4":
            start = input("Start date (YYYY-MM-DD): ")
            end = input("End date (YYYY-MM-DD): ")
            view_expenses(start_date=start, end_date=end)
        elif choice == "5":
            monthly_summary()
        elif choice == "6":
            print("👋 Exiting...")
            break
        else:
            print("❌ Invalid choice, try again.")

menu()
