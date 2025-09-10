from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.secret_key = 'qaweeortipyasdfghyrw'
db = SQLAlchemy(app)

ENTRY_DIR = 'entries'

os.makedirs(ENTRY_DIR, exist_ok=True)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(80), nullable=False)

    def __init__(self, username, email, password):
        self.username = username
        self.email = email
        self.password = password

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm = request.form['confirm_password']

        existing_user = User.query.filter_by(username=username).first()
        existing_email = User.query.filter_by(email=email).first()

        if existing_user:
            flash('Username already exists', 'danger')
        elif existing_email:
            flash('Email already in use', 'danger')
        elif password != confirm:
            flash('Passwords do not match', 'danger')
        else:
            new_user = User(username=username, email=email, password=password)
            db.session.add(new_user)
            db.session.commit()
            flash('Account created successfully', 'success')
            return redirect(url_for('login'))

    return render_template('SignUp.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user_id'] = user.id
            return redirect(url_for('dashboard'))
        else:
            flash('Login failed. Please check your credentials.', 'danger')

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' in session:
        return render_template('dashIndex.html')
    else:
        return redirect(url_for('login'))

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/new', methods=['GET', 'POST'])
def new():
    if request.method == 'POST':
        content = request.form['content']
        title = request.form['title']

        entry_dir = os.path.join(ENTRY_DIR, 'entries')
        os.makedirs(entry_dir, exist_ok=True)

        entry_filename = f'{title}.txt'
        entry_path = os.path.join(entry_dir, entry_filename)

        with open(entry_path, 'w') as entry_file:
            entry_file.write(content)

        return redirect(url_for('diary'))

    return render_template('new.html')


@app.route('/diary')
def diary():
    entry_dir = os.path.join(ENTRY_DIR, 'entries')
    entries = []

    if os.path.exists(entry_dir):
        existing_files = [f for f in os.listdir(entry_dir) if f.endswith('.txt')]
        for entry_file in existing_files:
            title = entry_file.split('.')[0]
            entries.append({'title': title})

    return render_template('diary.html', entries=entries)

@app.route('/entry/<title>')
def entry(title):
    entry_dir = os.path.join(ENTRY_DIR, 'entries')
    entry_filename = f'{title}.txt'
    entry_path = os.path.join(entry_dir, entry_filename)

    if os.path.exists(entry_path):
        with open(entry_path, 'r') as entry_file:
            content = entry_file.read()
        return render_template('entry.html', title=title, content=content)
    else:
        return redirect(url_for('diary'))
    
@app.route('/delete/<title>', methods=['POST'])
def delete_page(title):
    entry_dir = os.path.join(ENTRY_DIR, 'entries')
    entry_filename = f'{title}.txt'
    entry_path = os.path.join(entry_dir, entry_filename)

    if os.path.exists(entry_path):
        os.remove(entry_path)

    return redirect(url_for('diary'))

@app.route('/edit/<title>', methods = ['GET', 'POST'])
def edit(title):
    entry_dir = os.path.join(ENTRY_DIR, 'entries')
    entry_filename = f'{title}.txt'
    entry_path = os.path.join(entry_dir, entry_filename)

    if request.method == 'POST':
        new_title = request.form['title']
        content = request.form['content']

        if os.path.exists(entry_path):
            with open(entry_path, "w") as file:
                file.write(content)

            if title != new_title:
                new_entry_path = os.path.join(entry_dir, f'{new_title}.txt')
                os.rename(entry_path, new_entry_path)

            return redirect(url_for('diary'))
        
    if os.path.exists(entry_path):
        with open(entry_path, 'r') as file:
            content = file.read()
        return render_template('edit.html', title = title, content = content)
    
    else:
        return redirect(url_for('diary'))

if __name__ == '__main__':
    app.run(debug=True)
