import sqlite3
from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'library-secret'

def run_sql(sql, values=()):
    db = sqlite3.connect('library.db')
    rows = db.execute(sql, values).fetchall()
    db.commit()
    db.close()
    return rows

run_sql('CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY, title TEXT, status TEXT)')
run_sql('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)')
run_sql('CREATE TABLE IF NOT EXISTS loans (id INTEGER PRIMARY KEY, username TEXT, book_id INTEGER, borrowed_at TEXT, returned_at TEXT)')
for title in ['ประวัติศาสตร์ Hip Hop', 'แต่งตัวสไตล์ Hip Hop', 'Underground ไทย', 'ศิลปะการเขียนแรป', 'Streetwear มินิมอล', 'Trap คืออะไร ?', 'DJ and Producer', 'ทำบีทเบื้องต้น', 'กราฟฟิตี้ข้างถนน', 'รองเท้าผ้าใบกับฮิปฮอป']:
    if not run_sql('SELECT * FROM books WHERE title=?', (title,)):
        run_sql("INSERT INTO books (title, status) VALUES (?, 'ว่าง')", (title,))

@app.route('/')
def home():
    books = run_sql('SELECT * FROM books')
    return render_template('index.html', books=books)

@app.route('/register', methods=['GET', 'POST'])
def register():
    error = ''
    if request.method == 'POST':
        name = request.form['username']
        password = generate_password_hash(request.form['password'])
        if run_sql('SELECT * FROM users WHERE username=?', (name,)):
            error = 'ชื่อนี้มีคนใช้แล้ว'
        else:
            run_sql('INSERT INTO users (username, password) VALUES (?, ?)', (name, password))
            return redirect('/login')
    return render_template('auth.html', title='สมัครสมาชิก', error=error)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = ''
    if request.method == 'POST':
        name = request.form['username']
        user = run_sql('SELECT password FROM users WHERE username=?', (name,))
        if user and check_password_hash(user[0][0], request.form['password']):
            session.clear()
            session['user'] = name
            return redirect('/')
        error = 'ชื่อหรือรหัสผ่านไม่ถูกต้อง'
    return render_template('auth.html', title='เข้าสู่ระบบ', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/borrow', methods=['GET', 'POST'])
def borrow():
    if 'user' not in session:
        return redirect('/login')
    if request.method == 'POST':
        book_id = request.form['id']
        if run_sql("SELECT * FROM books WHERE id=? AND status='ว่าง'", (book_id,)):
            run_sql("UPDATE books SET status='ถูกยืมแล้ว' WHERE id=?", (book_id,))
            run_sql("INSERT INTO loans (username, book_id, borrowed_at) VALUES (?, ?, datetime('now','localtime'))", (session['user'], book_id))
        return redirect('/')
    books = run_sql("SELECT * FROM books WHERE status='ว่าง'")
    return render_template('action.html', title='ยืมหนังสือ', button='ยืม', books=books)

@app.route('/return', methods=['GET', 'POST'])
def return_book():
    if 'user' not in session:
        return redirect('/login')
    if request.method == 'POST':
        book_id = request.form['id']
        loan = run_sql('SELECT id FROM loans WHERE book_id=? AND username=? AND returned_at IS NULL', (book_id, session['user']))
        if loan:
            run_sql("UPDATE loans SET returned_at=datetime('now','localtime') WHERE id=?", (loan[0][0],))
            run_sql("UPDATE books SET status='ว่าง' WHERE id=?", (book_id,))
        return redirect('/')
    books = run_sql('SELECT books.* FROM books JOIN loans ON loans.book_id=books.id WHERE loans.username=? AND loans.returned_at IS NULL', (session['user'],))
    return render_template('action.html', title='คืนหนังสือ', button='คืน', books=books)

@app.route('/history')
def history():
    if 'user' not in session:
        return redirect('/login')
    loans = run_sql('SELECT books.title, loans.borrowed_at, loans.returned_at FROM loans JOIN books ON books.id=loans.book_id WHERE loans.username=? ORDER BY loans.id DESC', (session['user'],))
    return render_template('history.html', loans=loans)

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    error = ''
    if request.method == 'POST':
        if request.form['username'] == 'adminde3' and request.form['password'] == '4321':
            session.clear()
            session['admin'] = True
            return redirect('/admin')
        error = 'ชื่อหรือรหัสผ่านไม่ถูกต้อง'
    return render_template('auth.html', title='เข้าสู่ระบบผู้ดูแล', error=error)

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if 'admin' not in session:
        return redirect('/admin/login')
    if request.method == 'POST':
        run_sql("INSERT INTO books (title, status) VALUES (?, 'ว่าง')", (request.form['title'],))
        return redirect('/admin')
    users = run_sql('SELECT id, username FROM users')
    loans = run_sql('SELECT books.title, loans.username, loans.borrowed_at FROM loans JOIN books ON books.id=loans.book_id WHERE loans.returned_at IS NULL')
    return render_template('admin.html', users=users, loans=loans)

app.run(debug=True)