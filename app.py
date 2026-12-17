import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

def run_sql(sql, values=()):
    db = sqlite3.connect('library.db')
    rows = db.execute(sql, values).fetchall()
    db.commit()
    db.close()
    return rows

@app.route('/')
def home():
    books = run_sql('SELECT * FROM books')
    return render_template('index.html', books=books)

@app.route('/borrow', methods=['GET', 'POST'])
def borrow():
    if request.method == 'POST':
        run_sql("UPDATE books SET status='ถูกยืมแล้ว' WHERE id=?", (request.form['id'],))
        return redirect('/')
    books = run_sql("SELECT * FROM books WHERE status='ว่าง'")
    return render_template('action.html', title='ยืมหนังสือ', button='ยืม', books=books)

@app.route('/return', methods=['GET', 'POST'])
def return_book():
    if request.method == 'POST':
        run_sql("UPDATE books SET status='ว่าง' WHERE id=?", (request.form['id'],))
        return redirect('/')
    books = run_sql("SELECT * FROM books WHERE status='ถูกยืมแล้ว'")
    return render_template('action.html', title='คืนหนังสือ', button='คืน', books=books)

app.run(debug=True)