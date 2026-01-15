from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime

# ===== INITIALIZE APP WITH CACHE CONTROL =====
app = Flask(__name__)
app.secret_key = 'smart-green-community-2023-secret'

# STRONG CACHE CONTROL FOR DEVELOPMENT
@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'green.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy(app)

# ===== DATABASE MODELS =====
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    eco_score = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Challenge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    points = db.Column(db.Integer, default=10)
    category = db.Column(db.String(50))

class RecyclingItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    disposal = db.Column(db.String(100))
    tips = db.Column(db.Text)

# ===== EMERGENCY FIXES FOR BROWSER CACHE =====
@app.route('/mm.css')
def serve_css_directly():
    """Serve CSS directly - GUARANTEED to work"""
    try:
        css_path = os.path.join(app.root_path, 'static', 'mm.css')
        with open(css_path, 'r', encoding='utf-8') as f:
            css_content = f.read()
        return css_content, 200, {
            'Content-Type': 'text/css',
            'Cache-Control': 'no-store, no-cache, must-revalidate, max-age=0'
        }
    except Exception as e:
        return f"/* CSS Error: {e} */", 404

@app.route('/mm.js')
def serve_js_directly():
    """Serve JS directly - GUARANTEED to work"""
    try:
        js_path = os.path.join(app.root_path, 'static', 'mm.js')
        with open(js_path, 'r', encoding='utf-8') as f:
            js_content = f.read()
        return js_content, 200, {
            'Content-Type': 'application/javascript',
            'Cache-Control': 'no-store, no-cache, must-revalidate, max-age=0'
        }
    except Exception as e:
        return f"// JS Error: {e}", 404

# Also fix common wrong paths browsers try
@app.route('/static/css/mm.css')
def redirect_css_subfolder():
    return redirect(url_for('serve_css_directly'))

@app.route('/static/js/mm.js')
def redirect_js_subfolder():
    return redirect(url_for('serve_js_directly'))

# ===== BASIC PAGES ROUTES =====
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['email'] = user.email
            session['eco_score'] = user.eco_score
            session['logged_in'] = True
            
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form.get('confirm_password', '')
        
        # Check if passwords match
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('register'))
        
        # Check if user exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(username=username).first():
            flash('Username already taken!', 'error')
            return redirect(url_for('register'))
        
        # Create new user
        new_user = User(username=username, email=email)
        new_user.set_password(password)
        
        try:
            db.session.add(new_user)
            db.session.commit()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Registration failed: {str(e)}', 'error')
    
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        flash('Please login first', 'warning')
        return redirect(url_for('login'))
    
    # Get user data
    user = User.query.get(session['user_id'])
    
    # Get challenges
    challenges = Challenge.query.all()
    
    return render_template('dashboard.html', 
                         user=user,
                         challenges=challenges)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

# ===== ORIGINAL ROUTES =====
@app.route('/complete_challenge/<int:challenge_id>')
def complete_challenge(challenge_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user = User.query.get(session['user_id'])
    challenge = Challenge.query.get(challenge_id)
    
    if not challenge:
        return jsonify({'error': 'Challenge not found'}), 404
    
    # Add points to user
    user.eco_score += challenge.points
    session['eco_score'] = user.eco_score
    
    db.session.commit()
    
    flash(f'Challenge completed! +{challenge.points} points!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/api/recycling-items')
def get_recycling_items():
    items = RecyclingItem.query.all()
    items_list = []
    for item in items:
        items_list.append({
            'id': item.id,
            'name': item.name,
            'category': item.category,
            'disposal': item.disposal,
            'tips': item.tips
        })
    return jsonify(items_list)

@app.route('/api/calculate-carbon', methods=['POST'])
def calculate_carbon():
    data = request.json
    electricity = float(data.get('electricity', 0))
    car = float(data.get('car', 0))
    diet = data.get('diet', 'meat-light')
    
    # Simple calculation
    total_co2 = 0
    total_co2 += electricity * 0.5
    total_co2 += car * 4 * 0.2
    
    diet_multipliers = {
        'vegan': 1.0,
        'vegetarian': 1.5,
        'meat-light': 2.0,
        'meat-heavy': 3.0
    }
    
    total_co2 *= diet_multipliers.get(diet, 2.0)
    trees_needed = round(total_co2 / 21, 1)
    
    return jsonify({
        'co2': round(total_co2, 1),
        'trees': trees_needed
    })

# ===== DEBUG/HELPER ROUTES =====
@app.route('/debug/users')
def debug_users():
    users = User.query.all()
    result = []
    for user in users:
        result.append({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'score': user.eco_score
        })
    return jsonify(result)

@app.route('/debug/session')
def debug_session():
    return jsonify(dict(session))

@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'static_files': {
            'css_exists': os.path.exists(os.path.join(app.root_path, 'static', 'mm.css')),
            'js_exists': os.path.exists(os.path.join(app.root_path, 'static', 'mm.js'))
        }
    })

# ===== INITIALIZE DATABASE =====
def init_database():
    with app.app_context():
        db.create_all()
        
        # Create default test user
        if not User.query.filter_by(email='test@green.com').first():
            test_user = User(username='Test User', email='test@green.com')
            test_user.set_password('test123')
            db.session.add(test_user)
        
        # Add sample challenges
        if Challenge.query.count() == 0:
            challenges = [
                Challenge(title="Use reusable bags", 
                         description="Skip plastic bags for a week", 
                         points=20, category="shopping"),
                Challenge(title="Meat-free day", 
                         description="Go vegetarian for one day", 
                         points=15, category="food"),
                Challenge(title="5-minute shower", 
                         description="Limit shower to 5 minutes today", 
                         points=10, category="water"),
            ]
            db.session.bulk_save_objects(challenges)
        
        # Add recycling items
        if RecyclingItem.query.count() == 0:
            items = [
                RecyclingItem(name="Plastic Bottle", category="Plastic", 
                             disposal="Recycling Bin", tips="Remove cap and rinse"),
                RecyclingItem(name="Glass Jar", category="Glass", 
                             disposal="Recycling Bin", tips="Clean and remove labels"),
                RecyclingItem(name="Batteries", category="Hazardous", 
                             disposal="Special Collection", tips="Never throw in trash"),
            ]
            db.session.bulk_save_objects(items)
        
        db.session.commit()

# ===== RUN APP =====
if __name__ == '__main__':
    init_database()
    
    print("\n" + "="*60)
    print("🌿 GREEN COMMUNITY APP - FIXED VERSION")
    print("="*60)
    print(" URL: http://localhost:5000")
    print("🔧 Test account: test@green.com / test123")
    print("⚡ Emergency CSS: http://localhost:5000/mm.css")
    print("⚡ Emergency JS:  http://localhost:5000/mm.js")
    print("🩺 Health check: http://localhost:5000/health")
    print("="*60 + "\n")
    
    # Run on port 5001 to avoid cached port issues
    app.run(debug=True, port=5001)