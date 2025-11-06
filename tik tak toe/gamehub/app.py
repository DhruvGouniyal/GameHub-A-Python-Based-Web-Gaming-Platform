from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import os
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gamehub.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(15), unique=True, nullable=False)
    uid = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

def init_db():
    with app.app_context():
        # Only create tables if they don't exist (don't drop existing data)
        db.create_all()
        
        # Create a default admin user only if it doesn't exist
        if not User.query.filter_by(username='admin').first():
            admin = User(
                first_name='Admin',
                last_name='User',
                username='admin',
                email='admin@example.com',
                phone='1234567890',
                uid='ADMIN001'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Admin user created successfully!")

# Initialize database
init_db()

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('home'))
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        try:
            first_name = request.form.get('first_name')
            last_name = request.form.get('last_name')
            username = request.form.get('username')
            email = request.form.get('email')
            phone = request.form.get('phone')
            uid = request.form.get('uid')
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')

            # Validation
            if not all([first_name, last_name, username, email, phone, uid, password, confirm_password]):
                flash('All fields are required!', 'error')
                return redirect(url_for('signup'))

            if password != confirm_password:
                flash('Passwords do not match!', 'error')
                return redirect(url_for('signup'))

            if User.query.filter_by(username=username).first():
                flash('Username already exists!', 'error')
                return redirect(url_for('signup'))

            if User.query.filter_by(email=email).first():
                flash('Email already registered!', 'error')
                return redirect(url_for('signup'))

            if User.query.filter_by(phone=phone).first():
                flash('Phone number already registered!', 'error')
                return redirect(url_for('signup'))

            if User.query.filter_by(uid=uid).first():
                flash('UID already exists!', 'error')
                return redirect(url_for('signup'))

            user = User(
                first_name=first_name,
                last_name=last_name,
                username=username,
                email=email,
                phone=phone,
                uid=uid
            )
            user.set_password(password)
            db.session.add(user)
            db.session.commit()

            flash('Account created successfully! Please login.', 'success')
            return redirect(url_for('login'))

        except Exception as e:
            db.session.rollback()
            flash(f'Error creating account: {str(e)}', 'error')
            print(f"Signup error: {e}")  # For debugging
            return redirect(url_for('signup'))

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if 'quick_login' in request.form:
            # Demo account for quick login
            user = User.query.filter_by(username='demo_user').first()
            if not user:
                # Create demo account if it doesn't exist
                try:
                    user = User(
                        first_name='Demo',
                        last_name='User',
                        username='demo_user',
                        email='demo@example.com',
                        phone='9876543210',  # Different phone number to avoid conflict
                        uid='DEMO123'
                    )
                    user.set_password('demo123')
                    db.session.add(user)
                    db.session.commit()
                except Exception as e:
                    db.session.rollback()
                    # If user creation fails, try to find existing demo user
                    user = User.query.filter_by(username='demo_user').first()
                    if not user:
                        flash('Error creating demo account. Please try again.', 'error')
                        return redirect(url_for('login'))
            
            session['user_id'] = user.id
            session['username'] = user.username
            flash('Successfully logged in as demo user!', 'success')
            return redirect(url_for('loading'))
            
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash('Successfully logged in!', 'success')
            return redirect(url_for('loading'))
        else:
            flash('Invalid username or password!', 'error')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    flash('Successfully logged out!', 'success')
    return redirect(url_for('login'))

@app.route('/loading')
def loading():
    if 'user_id' not in session:
        flash('Please log in to access this page.', 'error')
        return redirect(url_for('login'))
    return render_template('loading.html')

@app.route('/home')
def home():
    if 'user_id' not in session:
        flash('Please log in to access this page.', 'error')
        return redirect(url_for('login'))
    return render_template('home.html')

@app.route('/about')
def about():
    if 'user_id' not in session:
        flash('Please log in to access this page.', 'error')
        return redirect(url_for('login'))
    return render_template('about.html')

@app.route('/games/snake')
def snake_game():
    if 'user_id' not in session:
        flash('Please log in to access this page.', 'error')
        return redirect(url_for('login'))
    return render_template('games/snake.html')

@app.route('/games/tictactoe')
def tictactoe_game():
    if 'user_id' not in session:
        flash('Please log in to access this page.', 'error')
        return redirect(url_for('login'))
    return render_template('games/tictactoe.html')

@app.route('/games/minesweeper')
def minesweeper_game():
    if 'user_id' not in session:
        flash('Please log in to access this page.', 'error')
        return redirect(url_for('login'))
    return render_template('games/minesweeper.html')

@app.route('/games/flappybird')
def flappybird_game():
    if 'user_id' not in session:
        flash('Please log in to access this page.', 'error')
        return redirect(url_for('login'))
    return render_template('games/flappybird.html')

@app.route('/games/tetris')
def tetris_game():
    if 'user_id' not in session:
        flash('Please log in to access this page.', 'error')
        return redirect(url_for('login'))
    return render_template('games/tetris.html')

@app.route('/games/sandtetris')
def sandtetris_game():
    if 'user_id' not in session:
        flash('Please log in to access this page.', 'error')
        return redirect(url_for('login'))
    return render_template('games/sandtetris.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
