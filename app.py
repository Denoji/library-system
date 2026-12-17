import sqlite3
from flask import Flask, render_template

app = Flask(__name__)

def get_db():
    return sqlite3.connect('library.db')

# สร้างตารางหนังสือ และใส่หนังสือตัวอย่าง
db = get_db()
db.execute('CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY, title TEXT, status TEXT)')
if db.execute('SELECT COUNT(*) FROM books').fetchone()[0] == 0:
    db.execute("INSERT INTO books (title, status) VALUES ('Java เบื้องต้น', 'ว่าง')")
    db.execute("INSERT INTO books (title, status) VALUES ('ฐานข้อมูล', 'ถูกยืมแล้ว')")
db.commit()
db.close()

@app.route('/')
def home():
    db = get_db()
    books = db.execute('SELECT * FROM books').fetchall()
    db.close()
    return render_template('index.html', books=books)

app.run(debug=True)