
import sqlite3

def create_table():

    conn = sqlite3.connect('expenses.db')

    cursor = conn.cursor()

    cursor.execute("""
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

create_table()
