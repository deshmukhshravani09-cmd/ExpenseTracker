
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)


# Database connection
def get_db_connection():
    conn = sqlite3.connect('expenses.db')
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            expense_date DATE NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Initialize database when application starts
create_table()


# Home page
@app.route('/')
def home():

    conn = get_db_connection()

    expenses = conn.execute(
        'SELECT * FROM expenses ORDER BY id ASC'
    ).fetchall()

    # Calculate total expenses
    total = conn.execute(
        'SELECT SUM(amount) FROM expenses'
    ).fetchone()[0]

    # Calculate monthly expenses
    monthly = conn.execute("""
        SELECT SUM(amount) FROM expenses
        WHERE strftime('%Y-%m', expense_date)
        = strftime('%Y-%m', 'now', 'localtime')
    """).fetchone()[0]

    conn.close()

    return render_template(
        'index.html',
        expenses=expenses,
        total=total or 0,
        monthly=monthly or 0
    )


# Add expense
@app.route('/add-expense', methods=['GET', 'POST'])
def add_expense():

    if request.method == 'POST':

        amount = float(request.form['amount'])

        if amount <= 0:
            return "Amount must be greater than zero", 400

        category = request.form['category']
        description = request.form['description']
        expense_date = request.form['expense_date']

        conn = get_db_connection()

        conn.execute("""
            INSERT INTO expenses
            (amount, category, description, expense_date)
            VALUES (?, ?, ?, ?)
        """, (amount, category, description, expense_date))

        conn.commit()
        conn.close()

        return redirect(url_for('home'))

    return render_template('add_expense.html')


# Edit expense
@app.route('/edit-expense/<int:id>', methods=['GET', 'POST'])
def edit_expense(id):

    conn = get_db_connection()

    expense = conn.execute(
        'SELECT * FROM expenses WHERE id = ?', (id,)
    ).fetchone()

    if expense is None:
        conn.close()
        return "Expense not found", 404

    if request.method == 'POST':

        amount = float(request.form['amount'])

        if amount <= 0:
            conn.close()
            return "Amount must be greater than zero", 400

        category = request.form['category']
        description = request.form['description']
        expense_date = request.form['expense_date']

        conn.execute("""
            UPDATE expenses
            SET amount = ?,
                category = ?,
                description = ?,
                expense_date = ?
            WHERE id = ?
        """, (amount, category, description, expense_date, id))

        conn.commit()
        conn.close()

        return redirect(url_for('home'))

    conn.close()

    return render_template(
        'edit_expense.html',
        expense=expense
    )


# Delete expense
@app.route('/delete-expense/<int:id>', methods=['POST'])
def delete_expense(id):

    conn = get_db_connection()

    conn.execute(
        'DELETE FROM expenses WHERE id = ?', (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=False)
