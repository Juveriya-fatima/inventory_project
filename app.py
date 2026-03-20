from flask import Flask, render_template, request, redirect, session
import sqlite3
import os
app = Flask(__name__)
app.secret_key = "secret123"

# ---------------------- Database Setup ----------------------
def init_db():
    conn = sqlite3.connect('inventory.db')
    conn.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)')
    conn.execute('CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT, qty INTEGER, user_id INTEGER)')
    conn.commit()
    conn.close()

def add_default_user():
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=?", ("Juveriya",))
    user = cursor.fetchone()
    if not user:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("Juveriya", "1234"))
        conn.commit()
    conn.close()

init_db()
add_default_user()

# ---------------------- Routes ----------------------

# Login
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('inventory.db')
        cursor = conn.cursor()
        user = cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        conn.close()
        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect('/dashboard')
        else:
            return "Invalid Username or Password ❌"
    return render_template('login.html')

# Signup
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('inventory.db')
        cursor = conn.cursor()
        existing = cursor.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if existing:
            conn.close()
            return "User already exists ❌"
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        user = cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password)).fetchone()
        session['user_id'] = user[0]
        session['username'] = user[1]
        conn.close()
        return redirect('/dashboard')
    return render_template('signup.html')

# Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/')
    username = session['username']
    return render_template('dashboard.html', username=username)

# Add Items
@app.route('/add', methods=['GET', 'POST'])
def add():
    if 'user_id' not in session:
        return redirect('/')
    if request.method == 'POST':
        name = request.form['name']
        qty = request.form['qty']
        user_id = session['user_id']
        conn = sqlite3.connect('inventory.db')
        conn.execute('INSERT INTO items (name, qty, user_id) VALUES (?, ?, ?)', (name, qty, user_id))
        conn.commit()
        conn.close()
        return redirect('/view_item')
    return render_template('add_item.html')

# View Items
@app.route('/view_item')
def view_item():
    if 'user_id' not in session:
        return redirect('/')
    user_id = session['user_id']
    conn = sqlite3.connect('inventory.db')
    items = conn.execute('SELECT * FROM items WHERE user_id=?', (user_id,)).fetchall()
    conn.close()
    return render_template('view.html', items=items)

# Edit Item
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if 'user_id' not in session:
        return redirect('/')
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    if request.method == 'POST':
        name = request.form['name']
        qty = request.form['qty']
        cursor.execute('UPDATE items SET name=?, qty=? WHERE id=?', (name, qty, id))
        conn.commit()
        conn.close()
        return redirect('/view_item')
    item = cursor.execute('SELECT * FROM items WHERE id=?', (id,)).fetchone()
    conn.close()
    return render_template('edit.html', item=item)

# Delete Item
@app.route('/delete/<int:id>')
def delete(id):
    if 'user_id' not in session:
        return redirect('/')
    conn = sqlite3.connect('inventory.db')
    conn.execute('DELETE FROM items WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect('/view_item')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# ---------------------- Run ----------------------
if __name__ == '__main__':
    app.run(debug=True)
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))