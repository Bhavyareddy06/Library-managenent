import qrcode
import os
QR_FOLDER = "static/qrcodes"
os.makedirs(QR_FOLDER, exist_ok=True)

def make_qr(book_id, title):
    # QR la enna data irukanum nu nee decide pannalam
    data = f"Book ID: {book_id} | Title: {title}"
    img = qrcode.make(data)
    path = f"{QR_FOLDER}/{book_id}.png"
    img.save(path)
    return path
from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

DATABASE = "library.db"


# Create database/table if it does not exist
def create_table():
    conn = sqlite3.connect(DATABASE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            location TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Home Page
@app.route("/")
def home():
    return render_template("index.html")

# book insert panna aprom
# Add Book
@app.route("/add", methods=["GET", "POST"])
def add_book():

    if request.method == "POST":

        title = request.form["title"]
        author = request.form["author"]
        category = request.form["category"]
        quantity = request.form["quantity"]
        location = request.form["location"]

        conn = sqlite3.connect(DATABASE)

        cursor = conn.execute("""
            INSERT INTO books
            (title, author, category, quantity, location)
            VALUES (?, ?, ?, ?, ?)
        """, (
            title,
            author,
            category,
            quantity,
            location
        ))

        conn.commit()
        book_id = cursor.lastrowid
        make_qr(book_id, title)

        conn.close()

        return redirect("/books")

    return render_template("add_book.html")


# View Books - A to Z
@app.route("/books")
def books():

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM books
        ORDER BY title ASC
    """)

    books = cursor.fetchall()

    conn.close()

    return render_template(
        "books.html",
        books=books
    )


# Search Books
@app.route("/search", methods=["GET", "POST"])
def search():

    books = []
    search_text = ""

    if request.method == "POST":

        search_text = request.form["search"]

        conn = sqlite3.connect(DATABASE)

        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM books
            WHERE title LIKE ?
               OR author LIKE ?
               OR category LIKE ?
               OR location LIKE ?
            ORDER BY title ASC
        """, (
            "%" + search_text + "%",
            "%" + search_text + "%",
            "%" + search_text + "%",
            "%" + search_text + "%"
        ))

        books = cursor.fetchall()

        conn.close()

    return render_template(
        "search.html",
        books=books,
        search_text=search_text
    )


# EDIT BOOK
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_book(id):

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    # When Update Book is clicked
    if request.method == "POST":

        title = request.form["title"]
        author = request.form["author"]
        category = request.form["category"]
        quantity = request.form["quantity"]
        location = request.form["location"]

        cursor.execute("""
            UPDATE books
            SET title = ?,
                author = ?,
                category = ?,
                quantity = ?,
                location = ?
            WHERE id = ?
        """, (
            title,
            author,
            category,
            quantity,
            location,
            id
        ))

        conn.commit()
        conn.close()

        return redirect("/books")

    # Get selected book
    cursor.execute(
        "SELECT * FROM books WHERE id = ?",
        (id,)
    )

    book = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_book.html",
        book=book
    )


# DELETE BOOK
@app.route("/delete/<int:id>")
def delete_book(id):

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM books WHERE id = ?",
        (id,)
    )

    conn.commit()

    conn.close()

    return redirect("/books")


# Run application
if __name__ == "__main__":

    create_table()

    app.run(debug=True)