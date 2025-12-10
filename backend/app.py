from flask import Flask, request, send_from_directory, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import cv2
import os
import numpy as np
from werkzeug.utils import secure_filename

# Flask app setup
app = Flask(__name__, static_folder='../frontend')
app.secret_key = 'your-secret-key-change-this-in-production'

# SQLite config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Folders setup (inside backend/)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
SKETCH_FOLDER = os.path.join(BASE_DIR, 'sketches')
CARTOON_FOLDER = os.path.join(BASE_DIR, 'cartoons')
OILPAINT_FOLDER = os.path.join(BASE_DIR, 'oilpaints')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(SKETCH_FOLDER, exist_ok=True)
os.makedirs(CARTOON_FOLDER, exist_ok=True)
os.makedirs(OILPAINT_FOLDER, exist_ok=True)

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)

# Initialize DB with default admin
def init_db():
    with app.app_context():
        db.drop_all()
        db.create_all()
        admin = User(username='admin', password='1234')
        db.session.add(admin)
        db.session.commit()
    print("✅ SQLite3 Database created: users.db")
    print("✅ Default login: admin / 1234")
    print("✅ Ready! Visit: http://127.0.0.1:5000")

init_db()

# AI Image Processing Functions
def image_to_cartoon(image_path):
    image = cv2.imread(image_path)
    color_smooth = cv2.bilateralFilter(image, 10, 250, 250)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray_blur = cv2.medianBlur(gray, 5)
    edges = cv2.adaptiveThreshold(
        gray_blur, 255,
        cv2.ADAPTIVE_THRESH_MEAN_C,
        cv2.THRESH_BINARY,
        9, 9
    )
    cartoon = cv2.bitwise_and(color_smooth, color_smooth, mask=edges)
    return cartoon

def image_to_oil_paint(image_path):
    image = cv2.imread(image_path)
    try:
        oil_paint = cv2.xphoto.oilPainting(image, size=7, dynRatio=1)
    except Exception:
        oil_paint = cv2.stylization(image, sigma_s=60, sigma_r=0.07)
    return oil_paint

def image_to_sketch(image_path):
    image = cv2.imread(image_path)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    invert = cv2.bitwise_not(gray)
    blur = cv2.GaussianBlur(invert, (21, 21), 0)
    inverted_blur = cv2.bitwise_not(blur)
    sketch = cv2.divide(gray, inverted_blur, scale=256.0)
    return sketch

# Routes
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('home'))
        else:
            return '''
            <!DOCTYPE html>
            <html>
            <head><title>Login Failed</title><link rel="stylesheet" href="/style.css"></head>
            <body>
                <div class="container">
                    <h1>Login Failed</h1>
                    <p style="color: #dc3545; font-size: 18px">Invalid username or password</p>
                    <a href="/" class="btn" style="background: linear-gradient(45deg, #dc3545, #c82333)">Try Again</a>
                </div>
            </body>
            </html>
            '''
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Image Filters</title>
        <link rel="stylesheet" href="/style.css">
    </head>
    <body>
        <div class="container">
            <h1>AI Image Filters Dashboard</h1>
            <p class="subtitle">Login to access professional AI image filters</p>
            <form action="/" method="POST" class="login-form">
                <input type="text" name="username" class="login-username" placeholder="Username" required>
                <input type="password" name="password" class="login-password" placeholder="Password" required>
                <button type="submit">Enter Dashboard</button>
            </form>
            <div class="demo-credentials">
                <p><strong>Demo Credentials:</strong></p>
                <p><code>admin</code> | <code>1234</code></p>
            </div>
            <a href="/register" class="btn" style="background: linear-gradient(45deg, #28a745, #20c997)">Create Account</a>
        </div>
    </body>
    </html>
    '''

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if User.query.filter_by(username=username).first():
            return '''
            <!DOCTYPE html>
            <html>
            <head><title>Error</title><link rel="stylesheet" href="/style.css"></head>
            <body>
                <div class="container">
                    <h1>Username Exists</h1>
                    <p style="color: #dc3545">Choose a different username</p>
                    <a href="/register" class="btn">Try Again</a>
                    <a href="/" class="btn">Login</a>
                </div>
            </body>
            </html>
            '''
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        return f'''
        <!DOCTYPE html>
        <html>
        <head><title>Success</title><link rel="stylesheet" href="/style.css"></head>
        <body>
            <div class="container">
                <h1>Account Created!</h1>
                <p><strong>{username}</strong> - Login now!</p>
                <a href="/" class="btn" style="background: #28a745">Go to Login</a>
            </div>
        </body>
        </html>
        '''
    return '''
    <!DOCTYPE html>
    <html>
    <head><title>Register</title><link rel="stylesheet" href="/style.css"></head>
    <body>
        <div class="container">
            <h1>Create Account</h1>
            <form action="/register" method="POST" class="login-form">
                <input type="text" name="username" placeholder="Username" required>
                <input type="password" name="password" placeholder="Password" required>
                <button type="submit">Register</button>
            </form>
            <a href="/" class="btn">Back to Login</a>
        </div>
    </body>
    </html>
    '''

@app.route('/db')
def view_db():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    users = User.query.all()
    table = '''
    <table style="width:100%; border-collapse:collapse;">
        <tr style="background:#007bff; color:white;"><th>ID</th><th>Username</th><th>Password</th></tr>
    '''
    for user in users:
        table += f'<tr style="border:1px solid #ddd;"><td>{user.id}</td><td>{user.username}</td><td>{user.password}</td></tr>'
    table += '</table>'
    return f'''
    <!DOCTYPE html>
    <html>
    <head><title>Database</title><link rel="stylesheet" href="/style.css"></head>
    <body>
        <div class="container">
            <h1>Database ({len(users)} users)</h1>
            {table}
            <br><a href="/home" class="btn">Dashboard</a>
        </div>
    </body>
    </html>
    '''

@app.route('/home')
def home():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    # index.html is in ../frontend relative to backend/app.py
    return send_from_directory('../frontend', 'index.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Serve CSS and JS from ../frontend
@app.route('/style.css')
def css():
    return send_from_directory('../frontend', 'style.css')

@app.route('/script.js')
def js():
    return send_from_directory('../frontend', 'script.js')

@app.route('/convert', methods=['POST'])
def convert():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    filter_type = request.form.get('filter')
    file = request.files.get('file')
    
    if not file or not file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        return 'Invalid file!'
    
    filename = secure_filename(file.filename)
    upload_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(upload_path)
    
    # Apply filter
    if filter_type == 'sketch':
        result_img = image_to_sketch(upload_path)
        result_folder = SKETCH_FOLDER
        result_url_folder = 'sketches'
    elif filter_type == 'cartoon':
        result_img = image_to_cartoon(upload_path)
        result_folder = CARTOON_FOLDER
        result_url_folder = 'cartoons'
    elif filter_type == 'oilpaint':
        result_img = image_to_oil_paint(upload_path)
        result_folder = OILPAINT_FOLDER
        result_url_folder = 'oilpaints'
    else:
        result_img = image_to_sketch(upload_path)
        result_folder = SKETCH_FOLDER
        result_url_folder = 'sketches'
    
    result_filename = f"{filter_type}_{filename}"
    result_path = os.path.join(result_folder, result_filename)
    cv2.imwrite(result_path, result_img)
    
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Filter Result</title>
        <link rel="stylesheet" href="/style.css">
    </head>
    <body>
        <div style="text-align: right; margin-bottom: 20px">
            <a href="/logout" class="btn" style="background: linear-gradient(45deg, #dc3545, #c82333)">Logout</a>
        </div>
        <div class="container">
            <h1>Filter Applied!</h1>
            <div class="image-pair">
                <div><h3>Original</h3><img src="/uploads/{filename}"></div>
                <div><h3>Result</h3><img src="/{result_url_folder}/{result_filename}"></div>
            </div>
            <a href="/{result_url_folder}/{result_filename}" download class="btn">Download Result</a>
            <br><a href="/home" class="btn">New Image</a>
        </div>
    </body>
    </html>
    '''

@app.route('/uploads/<filename>')
@app.route('/sketches/<filename>')
@app.route('/cartoons/<filename>')
@app.route('/oilpaints/<filename>')
def serve_file(filename):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    folder_map = {
        'uploads': UPLOAD_FOLDER,
        'sketches': SKETCH_FOLDER,
        'cartoons': CARTOON_FOLDER,
        'oilpaints': OILPAINT_FOLDER
    }
    folder_name = request.path.split('/')[1]  # 'uploads', 'sketches', etc.
    return send_from_directory(folder_map[folder_name], filename)

if __name__ == '__main__':
    app.run(debug=True)
