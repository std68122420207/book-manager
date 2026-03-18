import sqlite3
import os


DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "books.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            title   TEXT NOT NULL,
            author  TEXT NOT NULL,
            genre   TEXT,
            year    INTEGER,
            rating  REAL,
            notes   TEXT
        )
    """)
    conn.commit()
    conn.close()


# -------- CRUD --------

def insert_book(title, author, genre, year, rating, notes):
    conn = get_connection()
    conn.execute(
        "INSERT INTO books (title, author, genre, year, rating, notes) VALUES (?,?,?,?,?,?)",
        (title, author, genre, year, rating, notes),
    )
    conn.commit()
    conn.close()


def update_book(book_id, title, author, genre, year, rating, notes):
    conn = get_connection()
    conn.execute(
        """UPDATE books
           SET title=?, author=?, genre=?, year=?, rating=?, notes=?
           WHERE id=?""",
        (title, author, genre, year, rating, notes, book_id),
    )
    conn.commit()
    conn.close()


def delete_book(book_id):
    conn = get_connection()
    conn.execute("DELETE FROM books WHERE id=?", (book_id,))
    conn.commit()
    conn.close()


def fetch_all_books():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, title, author, genre, year, rating, notes FROM books ORDER BY id"
    ).fetchall()
    conn.close()
    return rows


def search_books(keyword):
    conn = get_connection()
    like = f"%{keyword}%"
    rows = conn.execute(
        """SELECT id, title, author, genre, year, rating, notes
           FROM books
           WHERE title LIKE ? OR author LIKE ? OR genre LIKE ? OR notes LIKE ?
           ORDER BY id""",
        (like, like, like, like),
    ).fetchall()
    conn.close()
    return rows
