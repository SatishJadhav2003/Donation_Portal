import os
from datetime import datetime
from contextlib import contextmanager

import psycopg2
from psycopg2.extras import RealDictCursor

# PostgreSQL connection settings
PG_HOST = os.getenv('PGHOST', 'localhost')
PG_PORT = os.getenv('PGPORT', '5432')
PG_DATABASE = os.getenv('PGDATABASE', 'donation_portal')
PG_USER = os.getenv('PGUSER', 'postgres')
PG_PASSWORD = os.getenv('PGPASSWORD', '')


def get_db_connection():
    """Get PostgreSQL connection."""
    return psycopg2.connect(
        host=PG_HOST,
        port=PG_PORT,
        dbname=PG_DATABASE,
        user=PG_USER,
        password=PG_PASSWORD,
        cursor_factory=RealDictCursor,
    )


@contextmanager
def db_cursor():
    """Context manager for PostgreSQL cursor with automatic commit/rollback."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        yield conn, cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Initialize PostgreSQL schema if it does not exist."""
    schema_sql = f"""
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        name TEXT NOT NULL,
        mobile_number TEXT NOT NULL UNIQUE,
        email TEXT NOT NULL UNIQUE,
        address TEXT NOT NULL,
        gender TEXT NOT NULL,
        problem TEXT NOT NULL,
        description TEXT NOT NULL,
        hashed_password TEXT NOT NULL,
        profile_pic_path TEXT,
        upi_qr_path TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS posts (
        id SERIAL PRIMARY KEY,
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        photo_path TEXT,
        upi_qr_path TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS donations (
        id SERIAL PRIMARY KEY,
        post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
        donor_name TEXT NOT NULL,
        mobile_number TEXT NOT NULL,
        amount NUMERIC(12, 2) NOT NULL,
        donation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE INDEX IF NOT EXISTS idx_posts_user_id ON posts(user_id);
    CREATE INDEX IF NOT EXISTS idx_donations_post_id ON donations(post_id);
    """

    with db_cursor() as (_, cursor):
        cursor.execute(schema_sql)

    print("✓ PostgreSQL database initialized")


# User Functions

def register_user(name, mobile_number, email, address, gender, problem, description, hashed_password, profile_pic_path, upi_qr_path):
    """Register a new user"""
    with db_cursor() as (conn, cursor):
        cursor.execute(
            '''
            INSERT INTO users (name, mobile_number, email, address, gender, problem, description, hashed_password, profile_pic_path, upi_qr_path)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            ''',
            (name, mobile_number, email, address, gender, problem, description, hashed_password, profile_pic_path, upi_qr_path),
        )
        return cursor.fetchone()['id']


def get_user_by_email(email):
    """Get user by email"""
    with db_cursor() as (_, cursor):
        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        user = cursor.fetchone()
        return dict(user) if user else None


def get_user_by_mobile(mobile_number):
    """Get user by mobile number"""
    with db_cursor() as (_, cursor):
        cursor.execute('SELECT * FROM users WHERE mobile_number = %s', (mobile_number,))
        user = cursor.fetchone()
        return dict(user) if user else None


def get_user_by_id(user_id):
    """Get user by ID"""
    with db_cursor() as (_, cursor):
        cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))
        user = cursor.fetchone()
        return dict(user) if user else None


# Post Functions

def create_post(user_id, title, description, photo_path, upi_qr_path):
    """Create a new donation post"""
    with db_cursor() as (_, cursor):
        cursor.execute(
            '''
            INSERT INTO posts (user_id, title, description, photo_path, upi_qr_path)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
            ''',
            (user_id, title, description, photo_path, upi_qr_path),
        )
        return cursor.fetchone()['id']


def get_all_posts():
    """Get all posts with user details"""
    with db_cursor() as (_, cursor):
        cursor.execute(
            '''
            SELECT posts.*, users.name, users.profile_pic_path
            FROM posts
            JOIN users ON posts.user_id = users.id
            ORDER BY posts.created_at DESC
            '''
        )
        return [dict(row) for row in cursor.fetchall()]


def get_post_by_id(post_id):
    """Get single post by ID"""
    with db_cursor() as (_, cursor):
        cursor.execute(
            '''
            SELECT posts.*, users.name, users.profile_pic_path
            FROM posts
            JOIN users ON posts.user_id = users.id
            WHERE posts.id = %s
            ''',
            (post_id,),
        )
        post = cursor.fetchone()
        return dict(post) if post else None


def get_user_posts(user_id):
    """Get all posts by a specific user"""
    with db_cursor() as (_, cursor):
        cursor.execute('SELECT * FROM posts WHERE user_id = %s ORDER BY created_at DESC', (user_id,))
        return [dict(row) for row in cursor.fetchall()]


def update_post(post_id, title, description, photo_path=None, upi_qr_path=None):
    """Update a donation post with optional image path updates"""
    query_parts = ['title = %s', 'description = %s']
    params = [title, description]

    if photo_path is not None:
        query_parts.append('photo_path = %s')
        params.append(photo_path)

    if upi_qr_path is not None:
        query_parts.append('upi_qr_path = %s')
        params.append(upi_qr_path)

    params.append(post_id)

    with db_cursor() as (_, cursor):
        cursor.execute(
            f'''
            UPDATE posts
            SET {', '.join(query_parts)}
            WHERE id = %s
            ''',
            params,
        )
        return cursor.rowcount > 0


def delete_post(post_id):
    """Delete a post and related donations"""
    with db_cursor() as (_, cursor):
        cursor.execute('DELETE FROM donations WHERE post_id = %s', (post_id,))
        cursor.execute('DELETE FROM posts WHERE id = %s', (post_id,))
        return cursor.rowcount > 0


# Donation Functions

def record_donation(post_id, donor_name, mobile_number, amount):
    """Record a new donation"""
    with db_cursor() as (_, cursor):
        cursor.execute(
            '''
            INSERT INTO donations (post_id, donor_name, mobile_number, amount)
            VALUES (%s, %s, %s, %s)
            RETURNING id
            ''',
            (post_id, donor_name, mobile_number, amount),
        )
        return cursor.fetchone()['id']


def get_post_donations(post_id):
    """Get all donations for a post"""
    with db_cursor() as (_, cursor):
        cursor.execute('SELECT * FROM donations WHERE post_id = %s ORDER BY donation_date DESC', (post_id,))
        return [dict(row) for row in cursor.fetchall()]


def get_total_donation_amount(post_id):
    """Get total donation amount for a post"""
    with db_cursor() as (_, cursor):
        cursor.execute('SELECT COALESCE(SUM(amount), 0) AS total FROM donations WHERE post_id = %s', (post_id,))
        result = cursor.fetchone()
        return result['total'] if result else 0


def get_user_received_donations(user_id):
    """Get all donations received for posts created by the given user"""
    with db_cursor() as (_, cursor):
        cursor.execute(
            '''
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
            WHERE posts.user_id = %s
            ORDER BY donations.donation_date DESC
            ''',
            (user_id,),
        )
        return [dict(row) for row in cursor.fetchall()]
