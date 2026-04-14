from flask import Flask, request, jsonify, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from flask_cors import CORS
from datetime import datetime
from db import (
    init_db, get_db_connection,
    register_user, get_user_by_email, get_user_by_id,
    create_post, get_all_posts, get_post_by_id, get_user_posts,
    record_donation, get_post_donations, get_total_donation_amount,
    update_post, delete_post, get_user_received_donations
)

app = Flask(__name__)
app.secret_key = '3c82538f17cf0d8f85ffe934368e74d5e3cc92c359f0901d56329054351d3324'
CORS(
    app,
    supports_credentials=True,
    origins=[
        'http://127.0.0.1:5500',
        'http://localhost:5500',
        'http://127.0.0.1:8000',
        'http://localhost:8000',
        'null'
    ]
)
app.config['SESSION_COOKIE_SAMESITE'] = 'None'
app.config['SESSION_COOKIE_SECURE'] = True

# File upload configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'jfif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file(file, folder_name):
    """Save uploaded file and return path"""
    if not file or file.filename == '':
        return None

    if not allowed_file(file.filename):
        return None

    filename = secure_filename(file.filename)
    # Add timestamp to make filename unique
    filename = f"{datetime.now().timestamp()}_{filename}"

    folder_path = os.path.join(UPLOAD_FOLDER, folder_name)
    os.makedirs(folder_path, exist_ok=True)

    file.save(os.path.join(folder_path, filename))
    return f"uploads/{folder_name}/{filename}"

@app.route('/uploads/<path:filename>', methods=['GET'])
def serve_upload(filename):
    """Serve uploaded files (profile photos, post photos, and QR images)."""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# ==================== AUTH ENDPOINTS ====================

@app.route('/register', methods=['POST'])
def register():
    """Register a new beneficiary"""
    try:
        # Check if it's form data with file upload
        if 'profile_photo' in request.files:
            name = request.form.get('name')
            mobile_number = request.form.get('mobile_number')
            email = request.form.get('email')
            address = request.form.get('address')
            gender = request.form.get('gender')
            problem = request.form.get('problem')
            description = request.form.get('description')
            password = request.form.get('password')
            profile_photo = request.files.get('profile_photo')
            upi_qr = request.files.get('upi_qr')
        else:
            # JSON data
            data = request.get_json()
            name = data.get('name')
            mobile_number = data.get('mobile_number')
            email = data.get('email')
            address = data.get('address')
            gender = data.get('gender')
            problem = data.get('problem')
            description = data.get('description')
            password = data.get('password')
            profile_photo = None
            upi_qr = None

        # Validation
        if not all([name, mobile_number, email, address, gender, problem, description, password]):
            return jsonify({'error': 'Missing required fields'}), 400

        # Check if user already exists
        if get_user_by_email(email):
            return jsonify({'error': 'Email already registered'}), 400

        # Save files
        profile_pic_path = save_file(profile_photo, 'profile_photos') if profile_photo else None
        upi_qr_path = save_file(upi_qr, 'qr_codes') if upi_qr else None

        # Hash password
        hashed_password = generate_password_hash(password)

        # Register user
        user_id = register_user(name, mobile_number, email, address, gender, problem, description, hashed_password, profile_pic_path, upi_qr_path)

        return jsonify({'message': 'Registration successful', 'user_id': user_id}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/login', methods=['POST'])
def login():
    """Beneficiary login"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400

        user = get_user_by_email(email)
        if not user:
            return jsonify({'error': 'Invalid email or password'}), 401

        # Check password
        if not check_password_hash(user['hashed_password'], password):
            return jsonify({'error': 'Invalid email or password'}), 401

        # Store user in session
        session['user_id'] = user['id']
        session['user_name'] = user['name']

        return jsonify({'message': 'Login successful', 'user_id': user['id'], 'name': user['name']}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/logout', methods=['POST'])
def logout():
    """Logout user"""
    session.clear()
    return jsonify({'message': 'Logout successful'}), 200

@app.route('/check-auth', methods=['GET'])
def check_auth():
    """Check if user is logged in"""
    if 'user_id' in session:
        return jsonify({'logged_in': True, 'user_id': session['user_id'], 'name': session.get('user_name')}), 200
    return jsonify({'logged_in': False}), 200

# ==================== POST ENDPOINTS ====================

@app.route('/create_post', methods=['POST'])
def create_donation_post():
    """Beneficiary creates a donation request"""
    try:
        # Check authentication
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401

        user_id = session['user_id']

        # Get form data
        title = request.form.get('title')
        description = request.form.get('description')
        photo = request.files.get('photo')
        upi_qr = request.files.get('upi_qr')

        if not title or not description:
            return jsonify({'error': 'Title and description required'}), 400

        # Save files
        photo_path = save_file(photo, 'profile_photos') if photo else None
        upi_qr_path = save_file(upi_qr, 'qr_codes') if upi_qr else None

        # Create post
        post_id = create_post(user_id, title, description, photo_path, upi_qr_path)

        return jsonify({'message': 'Post created successfully', 'post_id': post_id}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/posts', methods=['GET'])
def get_posts():
    """Get all donation posts"""
    try:
        posts = get_all_posts()

        # Convert to proper response format
        for post in posts:
            post['total_donations'] = get_total_donation_amount(post['id'])
            post['donation_count'] = len(get_post_donations(post['id']))

        return jsonify(posts), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    """Get single post details"""
    try:
        post = get_post_by_id(post_id)

        if not post:
            return jsonify({'error': 'Post not found'}), 404

        post_dict = dict(post)
        post_dict['total_donations'] = get_total_donation_amount(post_id)
        post_dict['donations'] = get_post_donations(post_id)
        post_dict['donation_count'] = len(post_dict['donations'])

        return jsonify(post_dict), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/my_posts', methods=['GET'])
def my_posts():
    """Get current user's posts"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401

        user_id = session['user_id']
        posts = get_user_posts(user_id)

        return jsonify(posts), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/user/<int:user_id>/posts', methods=['GET'])
def user_posts(user_id):
    """Get all posts for a specific user"""
    try:
        user = get_user_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        posts = get_user_posts(user_id)

        for post in posts:
            post['total_donations'] = get_total_donation_amount(post['id'])
            post['donation_count'] = len(get_post_donations(post['id']))

        return jsonify(posts), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/posts/<int:post_id>', methods=['PUT'])
def update_donation_post(post_id):
    """Update post title and description for owner only"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401

        post = get_post_by_id(post_id)
        if not post:
            return jsonify({'error': 'Post not found'}), 404

        if post['user_id'] != session['user_id']:
            return jsonify({'error': 'Not authorized to edit this post'}), 403

        if request.content_type and 'multipart/form-data' in request.content_type:
            title = (request.form.get('title') or '').strip()
            description = (request.form.get('description') or '').strip()
            photo = request.files.get('photo')
            upi_qr = request.files.get('upi_qr')
        else:
            data = request.get_json() or {}
            title = (data.get('title') or '').strip()
            description = (data.get('description') or '').strip()
            photo = None
            upi_qr = None

        if not title or not description:
            return jsonify({'error': 'Title and description required'}), 400

        photo_path = save_file(photo, 'profile_photos') if photo and photo.filename else None
        upi_qr_path = save_file(upi_qr, 'qr_codes') if upi_qr and upi_qr.filename else None

        if not update_post(post_id, title, description, photo_path=photo_path, upi_qr_path=upi_qr_path):
            return jsonify({'error': 'Unable to update post'}), 400

        return jsonify({'message': 'Post updated successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/posts/<int:post_id>', methods=['DELETE'])
def delete_donation_post(post_id):
    """Delete post for owner only"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401

        post = get_post_by_id(post_id)
        if not post:
            return jsonify({'error': 'Post not found'}), 404

        if post['user_id'] != session['user_id']:
            return jsonify({'error': 'Not authorized to delete this post'}), 403

        if not delete_post(post_id):
            return jsonify({'error': 'Unable to delete post'}), 400

        return jsonify({'message': 'Post deleted successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== DONATION ENDPOINTS ====================

@app.route('/donate', methods=['POST'])
def donate():
    """Record a donation"""
    try:
        data = request.get_json()
        post_id = data.get('post_id')
        donor_name = data.get('donor_name')
        mobile_number = data.get('mobile_number')
        amount = data.get('amount')

        if not all([post_id, donor_name, mobile_number, amount]):
            return jsonify({'error': 'Missing required fields'}), 400

        # Validate amount
        try:
            amount = float(amount)
            if amount <= 0:
                return jsonify({'error': 'Amount must be greater than 0'}), 400
        except ValueError:
            return jsonify({'error': 'Invalid amount'}), 400

        # Check if post exists
        post = get_post_by_id(post_id)
        if not post:
            return jsonify({'error': 'Post not found'}), 404

        # Record donation
        donation_id = record_donation(post_id, donor_name, mobile_number, amount)

        return jsonify({'message': 'Donation recorded successfully', 'donation_id': donation_id}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/post/<int:post_id>/donations', methods=['GET'])
def get_donations(post_id):
    """Get all donations for a post"""
    try:
        post = get_post_by_id(post_id)
        if not post:
            return jsonify({'error': 'Post not found'}), 404

        donations = get_post_donations(post_id)
        total_amount = get_total_donation_amount(post_id)

        return jsonify({
            'donations': donations,
            'total_amount': total_amount,
            'donation_count': len(donations)
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/user/<int:user_id>/received-donations', methods=['GET'])
def get_received_donations(user_id):
    """Get all donations received by a user across their posts"""
    try:
        user = get_user_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        donations = get_user_received_donations(user_id)
        total_amount = sum(float(item['amount']) for item in donations)

        return jsonify({
            'donations': donations,
            'total_amount': total_amount,
            'donation_count': len(donations)
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== UTILITY ENDPOINTS ====================

@app.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get user profile"""
    try:
        user = get_user_by_id(user_id)

        if not user:
            return jsonify({'error': 'User not found'}), 404

        # Remove password hash from response
        user_dict = dict(user)
        del user_dict['hashed_password']

        return jsonify(user_dict), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'API is running'}), 200

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# ==================== MAIN ====================

if __name__ == '__main__':
    # Initialize database
    init_db()

    # Run the app
    app.run(debug=True, host='127.0.0.1', port=5000)
