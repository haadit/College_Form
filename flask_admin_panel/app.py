import os
import json
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

from db_init import apply_enquiries_schema

env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)

app = Flask(__name__)
# Load secret key from environment or use a default
app.secret_key = os.environ.get('SECRET_KEY', 'super_secret_key_12345')

# Database configuration
DB_USER = os.environ.get('DB_USER', 'postgres')
DB_PASS = os.environ.get('DB_PASSWORD', 'Aa@12345')
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_PORT = os.environ.get('DB_PORT', '5432')
DB_NAME = os.environ.get('DB_NAME', 'svce_admissions')

def get_db_connection():
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            port=DB_PORT
        )
        return conn
    except Exception as e:
        print(f"Error connecting to the database: {e}")
        return None

def init_db():
    conn = get_db_connection()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS admin_users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    role VARCHAR(20) NOT NULL
                );
            """)
            # Ensure the default admin exists
            cur.execute("SELECT * FROM admin_users WHERE username = 'admin'")
            if not cur.fetchone():
                cur.execute("INSERT INTO admin_users (username, password, role) VALUES ('admin', 'admin123', 'admin')")
            apply_enquiries_schema(conn)
            conn.commit()
            cur.close()
        except Exception as e:
            print("Error initializing custom db tables:", e)
        finally:
            conn.close()

# Initialize tables during startup
init_db()

@app.route('/', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        conn = get_db_connection()
        if conn:
            cur = conn.cursor(cursor_factory=RealDictCursor)
            cur.execute("SELECT * FROM admin_users WHERE username = %s AND password = %s", (username, password))
            user = cur.fetchone()
            cur.close()
            conn.close()

            if user:
                session['username'] = user['username']
                session['role'] = user['role']
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password', 'error')
        else:
            flash('Database connection failed.', 'error')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('role', None)
    return redirect(url_for('login'))

VALID_FORM_FILTERS = ('enquiry', 'admission', 'registration')


@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))

    form_filter = request.args.get('form', 'enquiry')
    if form_filter not in VALID_FORM_FILTERS:
        form_filter = 'enquiry'

    conn = get_db_connection()
    enquiries = []
    enquiry_total = 0
    if conn:
        try:
            cur = conn.cursor(cursor_factory=RealDictCursor)
            cur.execute("SELECT COUNT(*) AS c FROM enquiries;")
            enquiry_total = cur.fetchone()['c'] or 0
            if form_filter == 'enquiry':
                cur.execute("SELECT * FROM enquiries ORDER BY id DESC;")
                enquiries = cur.fetchall()
            cur.close()
        except Exception as e:
            print(f"Error querying database: {e}")
            flash(f'Error fetching data from the database: {str(e)}', 'error')
        finally:
            conn.close()

    return render_template(
        'dashboard.html',
        user=session['username'],
        role=session.get('role'),
        enquiries=enquiries,
        form_filter=form_filter,
        enquiry_total=enquiry_total,
    )


@app.route('/enquiry/<int:enquiry_id>')
def enquiry_detail(enquiry_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    if not conn:
        flash('Database connection failed.', 'error')
        return redirect(url_for('dashboard'))

    row = None
    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT * FROM enquiries WHERE id = %s;", (enquiry_id,))
        row = cur.fetchone()
        cur.close()
    except Exception as e:
        print(f"Error loading enquiry: {e}")
        flash('Could not load enquiry.', 'error')
    finally:
        conn.close()

    if not row:
        abort(404)

    prefs = row.get('course_preferences')
    if isinstance(prefs, str):
        try:
            prefs = json.loads(prefs)
        except json.JSONDecodeError:
            prefs = []
    if prefs is None:
        prefs = []

    return render_template(
        'enquiry_detail.html',
        user=session['username'],
        role=session.get('role'),
        enquiry=row,
        course_preferences=prefs,
    )

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'username' not in session:
        return redirect(url_for('login'))
        
    if session.get('role') != 'admin':
        flash('You do not have permission to view settings.', 'error')
        return redirect(url_for('dashboard'))

    conn = get_db_connection()
    if request.method == 'POST':
        new_username = request.form.get('username')
        new_password = request.form.get('password')
        role = request.form.get('role')

        if conn:
            try:
                cur = conn.cursor()
                cur.execute("INSERT INTO admin_users (username, password, role) VALUES (%s, %s, %s)", 
                            (new_username, new_password, role))
                conn.commit()
                cur.close()
                flash('User added successfully!', 'success')
            except Exception as e:
                flash('Error adding user. Username might already exist.', 'error')
                print("Error adding user:", e)

    users = []
    if conn:
        try:
            cur = conn.cursor(cursor_factory=RealDictCursor)
            cur.execute("SELECT id, username, role FROM admin_users ORDER BY id ASC")
            users = cur.fetchall()
            cur.close()
        except Exception as e:
            print("Error retrieving users:", e)
        finally:
            conn.close()

    return render_template('settings.html', user=session['username'], role=session.get('role'), users=users)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
