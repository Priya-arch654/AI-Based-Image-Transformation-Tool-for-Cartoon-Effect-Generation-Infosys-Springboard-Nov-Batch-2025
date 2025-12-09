from flask import Flask, request, send_from_directory, session, redirect, url_for
# Flask: Creates web app | request: Reads uploaded files/form data | send_from_directory: Serves images/CSS/JS
# session: Remembers user login | redirect/url_for: Navigates between pages

import cv2
import os
import numpy as np
from werkzeug.utils import secure_filename
# cv2: OpenCV for AI filters | os: Creates folders | np: Math for image processing | secure_filename: Prevents hacker file names

# NEW DATABASE IMPORTS
from flask_sqlalchemy import SQLAlchemy
import hashlib
# SQLAlchemy: Database ORM | hashlib: Secure password hashing

app = Flask(__name__, static_folder='../frontend')
app.secret_key = 'your-secret-key-change-this-in-production'
# static_folder='../frontend': Serves HTML/CSS/JS from frontend folder | secret_key: Encrypts login sessions (like password)

# DATABASE CONFIGURATION - NEW!
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
SKETCH_FOLDER = os.path.join(BASE_DIR, 'sketches')
CARTOON_FOLDER = os.path.join(BASE_DIR, 'cartoons')
OILPAINT_FOLDER = os.path.join(BASE_DIR, 'oilpaints')
# uploads/ ← User photos | sketches/ ← Sketch results | cartoons/ ← Cartoon results | oilpaints/ ← Oil painting results

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(SKETCH_FOLDER, exist_ok=True)
os.makedirs(CARTOON_FOLDER, exist_ok=True)
os.makedirs(OILPAINT_FOLDER, exist_ok=True)

# NEW USER MODEL CLASS
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)

# NEW PASSWORD FUNCTIONS
def hash_password(password):
    """Convert plain password to secure hash"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hash_val):
    """Check if plain password matches stored hash"""
    return hash_password(password) == hash_val

# NEW: Create database and admin user (runs once)
with app.app_context():
    db.create_all()
    admin_exists = User.query.filter_by(username='admin').first()
    if not admin_exists:
        admin = User(username='admin', password_hash=hash_password('1234'))
        db.session.add(admin)
        db.session.commit()
        print("Created admin user: admin/1234")  # Console confirmation

# REMOVED: VALID_USER/VALID_PASS hardcoded values (now uses database)

def image_to_cartoon(image_path):  # Convert into cartoon style
    # STEP 1: Load color photo from file
    image = cv2.imread(image_path)
    
    # STEP 2: SMOOTH COLORS (FLAT CARTOON STYLE)
    # bilateralFilter = MAGIC: Smooths colors BUT keeps edges sharp
    color_smooth = cv2.bilateralFilter(image, 10, 250, 250)
    
    # STEP 3: Create BLACK & WHITE version (for edge detection)
    # RGB [255,128,0] → GRAY [128] (average brightness)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # STEP 4: Remove noise/tiny speckles (clean edges)
    # medianBlur = Takes 5x5 pixels → picks MIDDLE value (not average)
    gray_blur = cv2.medianBlur(gray, 5)
    
    # STEP 5: DETECT EDGES → Create BLACK OUTLINES
    # adaptiveThreshold = Smart edge finder (local brightness)
    # 255 = WHITE pixels | 9=9x9 neighborhood | 9=threshold offset
    edges = cv2.adaptiveThreshold(gray_blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9)
    
    # STEP 6: COMBINE! Smooth colors INSIDE black outlines
    # bitwise_and = MASKING:
    cartoon = cv2.bitwise_and(color_smooth, color_smooth, mask=edges)
    # Return cartoon image → Flask saves as "cartoon_photo.jpg"
    return cartoon

# convert into oil paint style
def image_to_oil_paint(image_path):
    image = cv2.imread(image_path)  # read file
    try:
        oil_paint = cv2.xphoto.oilPainting(image, size=7, dynRatio=1)  # dynRatio=1 → How thick paint blobs are, size=7 means 7*7 pixel
    except:
        oil_paint = cv2.stylization(image, sigma_s=60, sigma_r=0.07)  # sigma_s=60 → How far paint spreads (60 pixels) | sigma_r=0.07 → How much color changes allowed
    return oil_paint

def image_to_sketch(image_path):  # convert into sketchy style
    image = cv2.imread(image_path)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    invert = cv2.bitwise_not(gray)
    blur = cv2.GaussianBlur(invert, (21, 21), 0)
    inverted_blur = cv2.bitwise_not(blur)
    sketch = cv2.divide(gray, inverted_blur, scale=256.0)
    return sketch

@app.route('/', methods=['GET', 'POST'])  # GET is used to request data from the server, POST is used to send data to the server.
def login():
    if request.method == 'POST':
        username = request.form.get('username')  # User clicked "Enter Dashboard"
        password = request.form.get('password')
        # NEW: Database authentication instead of hardcoded
        user = User.query.filter_by(username=username).first()
        if user and verify_password(password, user.password_hash):
            session['logged_in'] = True
            return redirect(url_for('home'))  # navigate to home page
        # NEW: Show login error with database check
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Login Failed</title>
        <link rel="stylesheet" href="/style.css">
    </head>
    <body>
        <div class="container">
            <h1>Login Failed</h1>
            <p style="color: #dc3545; font-size: 18px;">Invalid credentials</p>
            <a href="/" class="btn" style="background: linear-gradient(45deg, #dc3545, #c82333);">Try Again</a>
        </div>
    </body>
    </html>
    '''

@app.route('/register', methods=['POST'])  # NEW REGISTER ROUTE
def register():
    username = request.form.get('username')
    password = request.form.get('password')
    if User.query.filter_by(username=username).first():
        return "Username exists! <a href='/'>Try Again</a>"
    new_user = User(username=username, password_hash=hash_password(password))
    db.session.add(new_user)
    db.session.commit()
    return redirect(url_for('login'))

@app.route('/home')
def home():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return send_from_directory('../frontend', 'index.html')

@app.route('/logout')
def logout():
    session.clear()  # Wash off VIP sticker
    return redirect(url_for('login'))

@app.route('/style.css')
def css():
    return send_from_directory('../frontend', 'style.css')

@app.route('/script.js')
def js():
    return send_from_directory('../frontend', 'script.js')

@app.route('/convert', methods=['POST'])
def convert():
    if not session.get('logged_in'):  # if user is not having login session it redirect to login page
        return redirect(url_for('login'))
    
    filter_type = request.form.get('filter', 'sketch')
    file = request.files.get('file')
    if not file:
        return "No file uploaded"
    if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        return "Invalid file type"
    
    filename = secure_filename(file.filename)
    upload_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(upload_path)
    
    # default setting
    if filter_type == 'sketch':
        result_img = image_to_sketch(upload_path)
        result_folder = 'sketches'
        result_prefix = 'sketch_'
        folder_obj = SKETCH_FOLDER
    elif filter_type == 'cartoon':
        result_img = image_to_cartoon(upload_path)
        result_folder = 'cartoons'
        result_prefix = 'cartoon_'
        folder_obj = CARTOON_FOLDER
    elif filter_type == 'oilpaint':
        result_img = image_to_oil_paint(upload_path)
        result_folder = 'oilpaints'
        result_prefix = 'oilpaint_'
        folder_obj = OILPAINT_FOLDER
    else:
        result_img = image_to_sketch(upload_path)
        result_folder = 'sketches'
        result_prefix = 'sketch_'
        folder_obj = SKETCH_FOLDER
    
    result_filename = f"{result_prefix}{filename}"
    result_path = os.path.join(folder_obj, result_filename)
    cv2.imwrite(result_path, result_img)
    
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Filter Result</title>
        <link rel="stylesheet" href="/style.css">
    </head>
    <body>
        <div class="container">
            <div style="text-align: right; margin-bottom: 20px;">
                <a href="/logout" class="btn" style="background: linear-gradient(45deg, #dc3545, #c82333);">Logout</a>
            </div>
            <h1>{"Oil Painting" if filter_type == "oilpaint" else filter_type.title()} Filter Applied!</h1>
            <div class="filter-info">
                <strong>Filter:</strong> {"Oil Painting" if filter_type == "oilpaint" else filter_type.title()} Effect
            </div>
            <div class="image-pair">
                <div>
                    <h3>Original Image</h3>
                    <img src="/uploads/{filename}" alt="Original">
                </div>
                <div>
                    <h3>{"Oil Painting" if filter_type == "oilpaint" else filter_type.title()}</h3>
                    <img src="/{result_folder}/{result_filename}" alt="Result">
                    <br><a href="/{result_folder}/{result_filename}" class="btn">Download Result</a>
                </div>
            </div>
            <div style="text-align: center; margin-top: 30px;">
                <a href="/home" class="btn">Convert New Image</a>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/uploads/<path:filename>')
@app.route('/sketches/<path:filename>')
@app.route('/cartoons/<path:filename>')
@app.route('/oilpaints/<path:filename>')
def servefile(filename):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    folder_map = {
        'uploads': UPLOAD_FOLDER,
        'sketches': SKETCH_FOLDER,
        'cartoons': CARTOON_FOLDER,
        'oilpaints': OILPAINT_FOLDER
    }
    folder = request.path.split('/')[1]
    return send_from_directory(folder_map[folder], filename)

if __name__ == '__main__':
    app.run(debug=True)
