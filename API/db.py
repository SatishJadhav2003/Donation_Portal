import sqlite3
import os
from datetime import datetime

# Database file path
DB_PATH = os.path.join(os.path.dirname(__file__), 'donation_portal.db')

def init_db():
    """Initialize database with schema"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Read and execute SQL schema
    with open(os.path.join(os.path.dirname(__file__), 'models.sql'), 'r') as f:
        cursor.executescript(f.read())

    conn.commit()
    conn.close()
    print("✓ Database initialized")

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn

# User Functions
def register_user(name, mobile_number, email, address, gender, problem, description, hashed_password, profile_pic_path, upi_qr_path):
    """Register a new user"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO users (name, mobile_number, email, address, gender, problem, description, hashed_password, profile_pic_path, upi_qr_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, mobile_number, email, address, gender, problem, description, hashed_password, profile_pic_path, upi_qr_path))

    conn.commit()
    user_id = cursor.lastrowid
    conn.close()

    return user_id

def get_user_by_email(email):
    """Get user by email"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()

    return dict(user) if user else None

def get_user_by_mobile(mobile_number):
    """Get user by mobile number"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM users WHERE mobile_number = ?', (mobile_number,))
    user = cursor.fetchone()
    conn.close()

    return dict(user) if user else None

def get_user_by_id(user_id):
    """Get user by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()

    return dict(user) if user else None

# Post Functions
def create_post(user_id, title, description, photo_path, upi_qr_path):
    """Create a new donation post"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO posts (user_id, title, description, photo_path, upi_qr_path)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, title, description, photo_path, upi_qr_path))

    conn.commit()
    post_id = cursor.lastrowid
    conn.close()

    return post_id

def get_all_posts():
    """Get all posts with user details"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT posts.*, users.name, users.profile_pic_path
        FROM posts
        JOIN users ON posts.user_id = users.id
        ORDER BY posts.created_at DESC
    ''')

    posts = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return posts

def get_post_by_id(post_id):
    """Get single post by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT posts.*, users.name, users.profile_pic_path
        FROM posts
        JOIN users ON posts.user_id = users.id
        WHERE posts.id = ?
    ''', (post_id,))

    post = cursor.fetchone()
    conn.close()

    return dict(post) if post else None

def get_user_posts(user_id):
    """Get all posts by a specific user"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT * FROM posts WHERE user_id = ? ORDER BY created_at DESC
    ''', (user_id,))

    posts = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return posts

def update_post(post_id, title, description, photo_path=None, upi_qr_path=None):
    """Update a donation post with optional image path updates"""
    conn = get_db_connection()
    cursor = conn.cursor()

    query_parts = ['title = ?', 'description = ?']
    params = [title, description]

    if photo_path is not None:
        query_parts.append('photo_path = ?')
        params.append(photo_path)

    if upi_qr_path is not None:
        query_parts.append('upi_qr_path = ?')
        params.append(upi_qr_path)

    params.append(post_id)

    cursor.execute(f'''
        UPDATE posts
        SET {', '.join(query_parts)}
        WHERE id = ?
    ''', params)

    conn.commit()
    affected = cursor.rowcount
    conn.close()

    return affected > 0

def delete_post(post_id):
    """Delete a post and related donations"""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Delete child rows first to avoid FK issues when foreign keys are not enforced.
    cursor.execute('DELETE FROM donations WHERE post_id = ?', (post_id,))
    cursor.execute('DELETE FROM posts WHERE id = ?', (post_id,))

    conn.commit()
    affected = cursor.rowcount
    conn.close()

    return affected > 0

# Donation Functions
def record_donation(post_id, donor_name, mobile_number, amount):
    """Record a new donation"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO donations (post_id, donor_name, mobile_number, amount)
        VALUES (?, ?, ?, ?)
    ''', (post_id, donor_name, mobile_number, amount))

    conn.commit()
    donation_id = cursor.lastrowid
    conn.close()

    return donation_id

def get_post_donations(post_id):
    """Get all donations for a post"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT * FROM donations WHERE post_id = ? ORDER BY donation_date DESC
    ''', (post_id,))

    donations = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return donations

def get_total_donation_amount(post_id):
    """Get total donation amount for a post"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT SUM(amount) as total FROM donations WHERE post_id = ?
    ''', (post_id,))

    result = cursor.fetchone()
    conn.close()

    return result['total'] or 0

def get_user_received_donations(user_id):
    """Get all donations received for posts created by the given user"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT
            donations.id,
            donations.post_id,
            donations.donor_name,
            donations.mobile_number,
            donations.amount,
            donations.donation_date,
            posts.title AS post_title
        FROM donations
        JOIN posts ON donations.post_id = posts.id
        WHERE posts.user_id = ?
        ORDER BY donations.donation_date DESC
    ''', (user_id,))

    donations = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return donations
