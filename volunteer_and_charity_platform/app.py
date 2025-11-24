import os
import re
from datetime import datetime
import mysql.connector
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, redirect, send_from_directory, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Database configuration
db_config = {
    'user': 'root',
    'password': '123456',
    'host': 'localhost',
    'database': 'volunteer_and_charity_platform'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

# Helper functions
def is_valid_email(email):
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_regex, email) is not None

def format_datetime(dt):
    if isinstance(dt, datetime):
        return dt.strftime('%Y-%m-%d %H:%M')
    elif isinstance(dt, str):
        return datetime.strptime(dt, '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d %H:%M')
    else:
        return dt

# Routes
@app.route('/')
def home():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get featured events
    cursor.execute("""
        SELECT e.*, c.organization_name 
        FROM events e
        JOIN charities c ON e.charity_id = c.charity_id
        WHERE e.status = 'approved' AND e.end_datetime > NOW()
        ORDER BY e.start_datetime
        LIMIT 5
    """)
    featured_events = cursor.fetchall()
    
    # Get featured charities
    cursor.execute("""
        SELECT * FROM charities
        ORDER BY charity_id DESC
        LIMIT 5
    """)
    featured_charities = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('home.html', featured_events=featured_events, featured_charities=featured_charities)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_name = request.form['user_name']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE user_name = %s", (user_name,))
        user = cursor.fetchone()
        
        if user and check_password_hash(user['password_hash'], password):
            if user['user_type'] == 'admin':
                flash('Please use the administrator login page.')
                cursor.close()
                conn.close()
                return redirect(url_for('admin_login'))
            
            #Check if the user has been disabled
            if user['is_disabled']:
                admin_info = None
                #Get the administrator information to disable the user
                admin_cursor = conn.cursor(dictionary=True)
                admin_cursor.execute("SELECT u.user_name, a.* FROM users u LEFT JOIN admins a ON u.user_id = a.admin_id WHERE u.user_type = 'admin' LIMIT 1")
                admin_info = admin_cursor.fetchone()
                admin_cursor.close()
                flash(f'Your account has been disabled by an administrator. Please contact {admin_info["user_name"]} (Name: {admin_info["first_name"]} {admin_info["last_name"]}) at (Phone Number: {admin_info["phone_number"]}) for assistance.')
                cursor.close()
                conn.close()
                return redirect(url_for('login'))

            # User authentication successful
            session['user_id'] = user['user_id']
            session['user_name'] = user['user_name']
            session['user_type'] = user['user_type']
            
            cursor.close()
            conn.close()
            
            # Redirect based on user type
            if user['user_type'] == 'volunteer':
                return redirect(url_for('volunteer_dashboard'))
            elif user['user_type'] == 'charity':
                return redirect(url_for('charity_dashboard'))
        else:
            flash('Invalid username or password.')
            cursor.close()
            conn.close()
    
    return render_template('login.html')

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        user_name = request.form['user_name']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE user_name = %s", (user_name,))
        user = cursor.fetchone()
        
        if user and check_password_hash(user['password_hash'], password):
            if user['user_type'] != 'admin':
                flash('Only administrators can log in here.')
                cursor.close()
                conn.close()
                return redirect(url_for('admin_login'))
            
            session['user_id'] = user['user_id']
            session['user_name'] = user['user_name']
            session['user_type'] = user['user_type']
            
            cursor.close()
            conn.close()
            
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password.')
            cursor.close()
            conn.close()
    
    return render_template('admin_login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user_name = request.form['user_name']
        password = request.form['password']
        password2 = request.form['password2']
        email = request.form['email']
        user_type = request.form['user_type']
        
        # Validate input
        errors = []
        if not user_name:
            errors.append('Username is required')
        if not password or not password2:
            errors.append('Password is required')
        if password != password2:
            errors.append('Passwords do not match')
        if not email:
            errors.append('Email is required')
        elif not is_valid_email(email):
            errors.append('Invalid email format')
        
        if errors:
            for error in errors:
                flash(error)
            return render_template('register.html')
        
        # Check if user_name or email already exists
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE user_name = %s OR email = %s", (user_name, email))
        existing_user = cursor.fetchone()
        
        if existing_user:
            if existing_user['user_name'] == user_name:
                flash('Username already exists.')
            if existing_user['email'] == email:
                flash('Email already exists.')
            cursor.close()
            conn.close()
            return render_template('register.html')
        
        # Create new user
        password_hash = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO users (user_name, password_hash, email, user_type) VALUES (%s, %s, %s, %s)",
            (user_name, password_hash, email, user_type)
        )
        user_id = cursor.lastrowid
        
        # Create profile based on user type
        if user_type == 'volunteer':
            cursor.execute(
                "INSERT INTO volunteers (volunteer_id, first_name, last_name) VALUES (%s, %s, %s)",
                (user_id, '', '')
            )
        elif user_type == 'charity':
            cursor.execute(
                "INSERT INTO charities (charity_id, organization_name, contact_person) VALUES (%s, %s, %s)",
                (user_id, '', '')
            )
        elif user_type == 'admin':
            cursor.execute(
                "INSERT INTO admins (admin_id, first_name, last_name) VALUES (%s, %s, %s)",
                (user_id, '', '')
            )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('user_name', None)
    session.pop('user_type', None)
    return redirect(url_for('home'))

# Volunteer Routes
@app.route('/volunteer/dashboard')
def volunteer_dashboard():
    if 'user_id' not in session or session['user_type'] != 'volunteer':
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get volunteer profile
    cursor.execute("SELECT * FROM volunteers WHERE volunteer_id = %s", (user_id,))
    profile = cursor.fetchone()
    
    # Get upcoming events
    cursor.execute("""
        SELECT e.*, r.status AS registration_status
        FROM events e
        JOIN registrations r ON e.event_id = r.event_id
        WHERE r.user_id = %s AND e.end_datetime > NOW()
        ORDER BY e.start_datetime
    """, (user_id,))
    upcoming_events = cursor.fetchall()
    
    # Get past events
    cursor.execute("""
        SELECT e.*, r.status AS registration_status
        FROM events e
        JOIN registrations r ON e.event_id = r.event_id
        WHERE r.user_id = %s AND e.end_datetime <= NOW()
        ORDER BY e.end_datetime DESC
    """, (user_id,))
    past_events = cursor.fetchall()
    
    # Calculate total hours
    cursor.execute("""
        SELECT SUM(TIMESTAMPDIFF(HOUR, e.start_datetime, e.end_datetime)) AS total_hours
        FROM events e
        JOIN registrations r ON e.event_id = r.event_id
        WHERE r.user_id = %s AND r.status = 'approved' AND e.end_datetime <= NOW()
    """, (user_id,))
    total_hours = cursor.fetchone()['total_hours'] or 0
    
    cursor.close()
    conn.close()
    
    return render_template('volunteer/dashboard.html', profile=profile, upcoming_events=upcoming_events, past_events=past_events, total_hours=total_hours)

@app.route('/volunteer/edit_profile', methods=['GET', 'POST'])
def volunteer_edit_profile():
    if 'user_id' not in session or session['user_type'] != 'volunteer':
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get volunteer profile
    cursor.execute("SELECT * FROM volunteers WHERE volunteer_id = %s", (user_id,))
    profile = cursor.fetchone()
    
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        phone_number = request.form['phone_number']
        address = request.form['address']
        skills = request.form['skills']
        
        # Update volunteer profile
        cursor.execute("""
            UPDATE volunteers
            SET first_name = %s, last_name = %s, phone_number = %s, address = %s, skills = %s
            WHERE volunteer_id = %s
        """, (first_name, last_name, phone_number, address, skills, user_id))
        conn.commit()
        
        flash('Profile updated successfully.')
        return redirect(url_for('volunteer_edit_profile'))
    
    cursor.close()
    conn.close()
    
    return render_template('volunteer/edit_profile.html', profile=profile)

@app.route('/volunteer/events')
def volunteer_events():
    if 'user_id' not in session or session['user_type'] != 'volunteer':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get all approved events
    cursor.execute("""
        SELECT e.*, c.organization_name 
        FROM events e
        JOIN charities c ON e.charity_id = c.charity_id
        WHERE e.status = 'approved' AND e.end_datetime > NOW()
        ORDER BY e.start_datetime
    """)
    events = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('volunteer/events.html', events=events)

@app.route('/volunteer/event/<int:event_id>')
def volunteer_event_details(event_id):
    if 'user_id' not in session or session['user_type'] != 'volunteer':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    resources = []
    
    # Get event details
    cursor.execute("""
        SELECT 
            e.event_id,
            e.title,
            e.description AS event_description,
            e.cause,
            e.location,
            e.start_datetime,
            e.end_datetime,
            e.max_volunteers,
            e.skills,
            e.status,
            e.charity_id,
            e.creation_date,
            c.organization_name,
            c.contact_person,
            c.phone_number,
            c.address,
            c.description AS charity_description,
            c.website
        FROM events e
        JOIN charities c ON e.charity_id = c.charity_id
        WHERE e.event_id = %s
    """, (event_id,))
    event = cursor.fetchone()

    # Retrieve uploaded resources
    cursor.execute("""
        SELECT resource_id, file_path 
        FROM resources 
        WHERE event_id = %s
    """, (event_id,))
    resources = cursor.fetchall()
    
    # Check if volunteer is already registered
    cursor.execute("""
        SELECT * FROM registrations 
        WHERE user_id = %s AND event_id = %s
    """, (session['user_id'], event_id))
    registration = cursor.fetchone()
    
    cursor.close()
    conn.close()
    
    return render_template('volunteer/event_details.html', event=event, registration=registration, resources=resources)

@app.route('/volunteer/register_event/<int:event_id>', methods=['POST'])
def volunteer_register_event(event_id):
    from_param = request.form.get('from')

    if 'user_id' not in session or session['user_type'] != 'volunteer':
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Check if already registered
    cursor.execute("SELECT * FROM registrations WHERE user_id = %s AND event_id = %s", (user_id, event_id))
    existing_registration = cursor.fetchone()
    
    if existing_registration:
        flash('You have already registered for this event.')
    else:
        # Check if event is approved and not full
        cursor.execute("SELECT * FROM events WHERE event_id = %s AND status = 'approved'", (event_id,))
        event = cursor.fetchone()
        
        if not event:
            flash('Event not found or not approved.')
        else:
            cursor.execute("""
                SELECT COUNT(*) AS count 
                FROM registrations 
                WHERE event_id = %s AND status = 'approved'
            """, (event_id,))
            current_volunteers = cursor.fetchone()['count']
            
            if current_volunteers >= event['max_volunteers']:
                flash('This event is already full.')
            else:
                # Create registration
                cursor.execute("""
                    INSERT INTO registrations (user_id, event_id, status)
                    VALUES (%s, %s, 'pending')
                """, (user_id, event_id))
                conn.commit()
                flash('Registration successful! Waiting for approval.')
    
    cursor.close()
    conn.close()

    # Passing the 'from' parameter during redirection
    redirect_params = {'event_id': event_id}
    if from_param:
        redirect_params['from'] = from_param  # The key of the dictionary can be 'from' to avoid triggering syntax errors
    
    return redirect(url_for('volunteer_event_details', **redirect_params))

@app.route('/volunteer/my_events')
def volunteer_my_events():
    if 'user_id' not in session or session['user_type'] != 'volunteer':
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get upcoming events
    cursor.execute("""
        SELECT e.*, r.status AS registration_status
        FROM events e
        JOIN registrations r ON e.event_id = r.event_id
        WHERE r.user_id = %s AND e.end_datetime > NOW()
        ORDER BY e.start_datetime
    """, (user_id,))
    upcoming_events = cursor.fetchall()
    
    # Get past events
    cursor.execute("""
        SELECT e.*, r.status AS registration_status
        FROM events e
        JOIN registrations r ON e.event_id = r.event_id
        WHERE r.user_id = %s AND e.end_datetime <= NOW()
        ORDER BY e.end_datetime DESC
    """, (user_id,))
    past_events = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('volunteer/my_events.html', upcoming_events=upcoming_events, past_events=past_events)

# Charity Routes
@app.route('/charity/dashboard')
def charity_dashboard():
    if 'user_id' not in session or session['user_type'] != 'charity':
        return redirect(url_for('login'))
    
    charity_id = session['user_id']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get charity profile
    cursor.execute("SELECT * FROM charities WHERE charity_id = %s", (charity_id,))
    profile = cursor.fetchone()
    
    # Get upcoming events
    cursor.execute("""
        SELECT * FROM events 
        WHERE charity_id = %s AND end_datetime > NOW()
        ORDER BY start_datetime
    """, (charity_id,))
    upcoming_events = cursor.fetchall()
    
    # Get volunteer sign-ups
    cursor.execute("""
        SELECT e.event_id, e.title, e.max_volunteers, COUNT(r.user_id) AS volunteers 
        FROM events e
        LEFT JOIN registrations r ON e.event_id = r.event_id
        WHERE e.charity_id = %s AND e.status = 'approved' AND e.end_datetime > NOW()
        GROUP BY e.event_id, e.title, e.max_volunteers
    """, (charity_id,))
    volunteer_signups = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('charity/dashboard.html', profile=profile, upcoming_events=upcoming_events, volunteer_signups=volunteer_signups)

# Charity Routes
@app.route('/charity/edit_profile', methods=['GET', 'POST'])
def charity_edit_profile():
    if 'user_id' not in session or session['user_type'] != 'charity':
        return redirect(url_for('login'))
    
    charity_id = session['user_id']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get charity profile
    cursor.execute("SELECT * FROM charities WHERE charity_id = %s", (charity_id,))
    profile = cursor.fetchone()
    
    if request.method == 'POST':
        organization_name = request.form['organization_name']
        contact_person = request.form['contact_person']
        phone_number = request.form['phone_number']
        address = request.form['address']
        description = request.form['description']
        website = request.form['website']
        
        # Update charity profile
        cursor.execute("""
            UPDATE charities
            SET organization_name = %s, contact_person = %s, phone_number = %s, address = %s, description = %s, website = %s
            WHERE charity_id = %s
        """, (organization_name, contact_person, phone_number, address, description, website, charity_id))
        conn.commit()
        
        flash('Profile updated successfully.')
        return redirect(url_for('charity_edit_profile'))
    
    cursor.close()
    conn.close()
    
    return render_template('charity/edit_profile.html', profile=profile)

app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'docx', 'xlsx', 'zip'}
app.config['MAX_FILE_SIZE'] = 1 * 1024 * 1024 * 1024

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/charity/create_event', methods=['GET', 'POST'])
def charity_create_event():
    if 'user_id' not in session or session['user_type'] != 'charity':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        cause = request.form['cause']
        location = request.form['location']
        start_datetime = request.form['start_datetime']
        end_datetime = request.form['end_datetime']
        max_volunteers = request.form['max_volunteers']
        skills = request.form.get('skills', '')
        resources = request.files.getlist('resources')

        # Validate input
        errors = []
        if not title:
            errors.append('Title is required')
        if not description:
            errors.append('Description is required')
        if not cause:
            errors.append('Cause is required')
        if not location:
            errors.append('Location is required')
        if not start_datetime or not end_datetime:
            errors.append('Start and end datetime are required')
        if start_datetime >= end_datetime:
            errors.append('End datetime must be after start datetime')
        if not max_volunteers or not max_volunteers.isdigit() or int(max_volunteers) < 1:
            errors.append('Max volunteers must be a positive integer')

        # Check if the file exceeds the size limit
        for file in resources:
            if file and file.content_length > app.config['MAX_FILE_SIZE']:
                errors.append('File "' + file.filename + '" exceeds the maximum allowed size of 1GB.')
        
        # Check if the file type is allowed
        for file in resources:
            if file and not allowed_file(file.filename):
                errors.append('File "' + file.filename + '" has an unsupported file type.')
        
        if errors:
            for error in errors:
                flash(error)
            return render_template('charity/create_event.html')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Create event
        cursor.execute("""
            INSERT INTO events (title, description, cause, location, start_datetime, end_datetime, max_volunteers, skills, charity_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (title, description, cause, location, start_datetime, end_datetime, max_volunteers, skills, session['user_id']))
        event_id = cursor.lastrowid

        # Create an exclusive folder for the event
        event_folder = os.path.join(app.config['UPLOAD_FOLDER'], f"event_{event_id}")
        if not os.path.exists(event_folder):
            os.makedirs(event_folder)

        # Save uploaded files
        for file in resources:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(event_folder, filename)
                file.save(filepath)
                
                # Insert into the resources table
                cursor.execute("""
                    INSERT INTO resources (event_id, file_path)
                    VALUES (%s, %s)
                """, (event_id, filepath))

        conn.commit()
        
        cursor.close()
        conn.close()
        
        flash('Event created successfully! It will be reviewed by an administrator.')
        return redirect(url_for('charity_dashboard'))
    
    return render_template('charity/create_event.html')

@app.route('/charity/manage_events')
def charity_manage_events():
    if 'user_id' not in session or session['user_type'] != 'charity':
        return redirect(url_for('login'))
    
    charity_id = session['user_id']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get upcoming events
    cursor.execute("""
        SELECT * FROM events 
        WHERE charity_id = %s AND end_datetime > NOW()
        ORDER BY start_datetime DESC
    """, (charity_id,))
    upcoming_events = cursor.fetchall()
    
    # Get past events
    cursor.execute("""
        SELECT * FROM events 
        WHERE charity_id = %s AND end_datetime <= NOW()
        ORDER BY start_datetime DESC
    """, (charity_id,))
    past_events = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('charity/manage_events.html', upcoming_events=upcoming_events, past_events=past_events)

@app.route('/charity/event/<int:event_id>', methods=['GET', 'POST'])
def charity_edit_event(event_id):
    if 'user_id' not in session or session['user_type'] != 'charity':
        return redirect(url_for('login'))
    
    charity_id = session['user_id']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Check if event belongs to this charity
    cursor.execute("SELECT * FROM events WHERE event_id = %s AND charity_id = %s", (event_id, charity_id))
    event = cursor.fetchone()
    
    if not event:
        flash('Event not found or you do not have permission to edit it.')
        cursor.close()
        conn.close()
        return redirect(url_for('charity_manage_events'))
    
    applications = []
    resources = []
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        cause = request.form['cause']
        location = request.form['location']
        start_datetime = request.form['start_datetime']
        end_datetime = request.form['end_datetime']
        max_volunteers = request.form['max_volunteers']
        skills = request.form.get('skills', '')
        resources = request.files.getlist('resources')
        
        # Validate input
        errors = []
        if not title:
            errors.append('Title is required')
        if not description:
            errors.append('Description is required')
        if not cause:
            errors.append('Cause is required')
        if not location:
            errors.append('Location is required')
        if not start_datetime or not end_datetime:
            errors.append('Start and end datetime are required')
        if start_datetime >= end_datetime:
            errors.append('End datetime must be after start datetime')
        if not max_volunteers or not max_volunteers.isdigit() or int(max_volunteers) < 1:
            errors.append('Max volunteers must be a positive integer')

        # Check if the file exceeds the size limit
        for file in resources:
            if file and file.content_length > app.config['MAX_FILE_SIZE']:
                errors.append('File "' + file.filename + '" exceeds the maximum allowed size of 1GB.')
        
        # Check if the file type is allowed
        for file in resources:
            if file and not allowed_file(file.filename):
                errors.append('File "' + file.filename + '" has an unsupported file type.')
        
        if errors:
            for error in errors:
                flash(error)
            return render_template('charity/edit_event.html', event=event, resources=resources)
        
        # Update event
        cursor.execute("""
            UPDATE events
            SET title = %s, description = %s, cause = %s, location = %s, 
                start_datetime = %s, end_datetime = %s, max_volunteers = %s, skills = %s
            WHERE event_id = %s
        """, (title, description, cause, location, start_datetime, end_datetime, max_volunteers, skills, event_id))

        # Ensure that the exclusive folder for the event exists
        event_folder = os.path.join(app.config['UPLOAD_FOLDER'], f"event_{event_id}")
        if not os.path.exists(event_folder):
            os.makedirs(event_folder)

        # Ensure that the upload directory exists
        if not os.path.exists(app.config['UPLOAD_FOLDER']):
            os.makedirs(app.config['UPLOAD_FOLDER'])
        
        # Save uploaded files
        for file in resources:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(event_folder, filename)
                file.save(filepath)
                
                # Insert into the resources table
                cursor.execute("""
                    INSERT INTO resources (event_id, file_path)
                    VALUES (%s, %s)
                """, (event_id, filepath))

        conn.commit()
        
        flash('Event updated successfully.')

        from_param = request.form.get('from')
        redirect_params = {'event_id': event_id}
        if from_param:
            redirect_params['from'] = from_param

        cursor.close()
        conn.close()

        return redirect(url_for('charity_edit_event', resources=resources, **redirect_params))
    
    # Get volunteer applications
    cursor.execute("""
        SELECT v.volunteer_id, v.first_name, v.last_name, v.skills, v.phone_number, v.address,
               u.email, u.registration_date, u.is_disabled,
               r.registration_id, r.status 
        FROM volunteers v
        JOIN users u ON v.volunteer_id = u.user_id
        JOIN registrations r ON v.volunteer_id = r.user_id
        WHERE r.event_id = %s
    """, (event_id,))
    applications = cursor.fetchall()

    # Retrieve uploaded resources
    cursor.execute("""
        SELECT resource_id, file_path 
        FROM resources 
        WHERE event_id = %s
    """, (event_id,))
    resources = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('charity/edit_event.html', event=event, applications=applications, resources=resources)

@app.route('/charity/delete_resource/<int:resource_id>', methods=['POST'])
def charity_delete_resource(resource_id):
    if 'user_id' not in session or session['user_type'] != 'charity':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get the file path and event_id to delete it from the server
    cursor.execute("SELECT file_path, event_id FROM resources WHERE resource_id = %s", (resource_id,))
    resource_data = cursor.fetchone()
    file_path, event_id = resource_data
    event_folder = os.path.join(app.config['UPLOAD_FOLDER'], f"event_{event_id}")
    
    # Delete the resource from the database
    cursor.execute("DELETE FROM resources WHERE resource_id = %s", (resource_id,))
    
    # Delete the file from the server
    if os.path.exists(file_path):
        os.remove(file_path)

    # Check if the folder is empty, delete the folder if it is empty
    if os.path.exists(event_folder):
        if len(os.listdir(event_folder)) == 0:
            os.rmdir(event_folder)
    
    conn.commit()

    from_param = request.form.get('from')
    redirect_params = {'event_id': event_id}
    if from_param:
        redirect_params['from'] = from_param

    cursor.close()
    conn.close()
    
    flash('Resource deleted successfully.')
    return redirect(url_for('charity_edit_event', **redirect_params))

@app.route('/download/<path:file_path>')
def download_file(file_path):
    # Retrieve the directory and file name where the file is located
    directory = os.path.dirname(file_path)
    filename = os.path.basename(file_path)
    
    return send_from_directory(directory, filename, as_attachment=True)

@app.route('/charity/delete_event/<int:event_id>', methods=['POST'])
def charity_delete_event(event_id):
    if 'user_id' not in session or session['user_type'] != 'charity':
        return redirect(url_for('login'))
    
    charity_id = session['user_id']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if the event belongs to the charity
    cursor.execute("SELECT * FROM events WHERE event_id = %s AND charity_id = %s", (event_id, charity_id))
    event = cursor.fetchone()
    
    if not event:
        flash('Event not found or you do not have permission to delete it.')
        return redirect(url_for('charity_manage_events'))
    
    # Delete related resources from database and server
    cursor.execute("SELECT file_path FROM resources WHERE event_id = %s", (event_id,))
    resources = cursor.fetchall()
    
    for resource in resources:
        file_path = resource[0]
        if os.path.exists(file_path):
            os.remove(file_path)
    
    cursor.execute("DELETE FROM resources WHERE event_id = %s", (event_id,))
    
    # Delete the event
    cursor.execute("DELETE FROM events WHERE event_id = %s", (event_id,))
    conn.commit()
    
    # Delete the event folder if it exists and is empty
    event_folder = os.path.join(app.config['UPLOAD_FOLDER'], f"event_{event_id}")
    if os.path.exists(event_folder):
        if len(os.listdir(event_folder)) == 0:
            os.rmdir(event_folder)
    
    flash('Event and associated resources deleted successfully.')
    return redirect(url_for('charity_manage_events'))

@app.route('/charity/approve_application/<int:application_id>/<string:status>', methods=['POST'])
def charity_approve_application(application_id, status):
    if 'user_id' not in session or session['user_type'] != 'charity':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Update application status
    cursor.execute("UPDATE registrations SET status = %s WHERE registration_id = %s", (status, application_id))
    conn.commit()
    
    # Get event_id from the application
    cursor.execute("SELECT event_id FROM registrations WHERE registration_id = %s", (application_id,))
    event_id = cursor.fetchone()[0]

    from_param = request.form.get('from')
    redirect_params = {'event_id': event_id}
    if from_param:
        redirect_params['from'] = from_param
    
    cursor.close()
    conn.close()
    
    flash('Application status updated successfully.')
    return redirect(url_for('charity_edit_event', **redirect_params))

# Admin Routes
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get statistics
    cursor.execute("SELECT COUNT(*) AS count FROM users WHERE user_type = 'volunteer'")
    volunteer_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) AS count FROM users WHERE user_type = 'charity'")
    charity_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) AS count FROM events WHERE status = 'approved'")
    approved_event_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) AS count FROM events WHERE status = 'pending'")
    pending_event_count = cursor.fetchone()['count']
    
    cursor.close()
    conn.close()
    
    return render_template('admin/dashboard.html', volunteer_count=volunteer_count,charity_count=charity_count, approved_event_count=approved_event_count, pending_event_count=pending_event_count)

@app.route('/admin/view_event/<int:event_id>')
def admin_view_event(event_id):
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    resources = []
    
    # Get event details
    cursor.execute("""
        SELECT 
            e.event_id,
            e.title,
            e.description AS event_description,
            e.cause,
            e.location,
            e.start_datetime,
            e.end_datetime,
            e.max_volunteers,
            e.skills,
            e.status,
            e.charity_id,
            e.creation_date,
            c.organization_name,
            c.contact_person,
            c.phone_number,
            c.address,
            c.description AS charity_description,
            c.website
        FROM events e
        JOIN charities c ON e.charity_id = c.charity_id
        WHERE e.event_id = %s
    """, (event_id,))
    event = cursor.fetchone()
    
    # Get volunteer applications
    cursor.execute("""
        SELECT v.volunteer_id, v.first_name, v.last_name, v.skills, v.phone_number, v.address,
               u.email, u.registration_date, u.is_disabled,
               r.registration_id, r.status 
        FROM volunteers v
        JOIN users u ON v.volunteer_id = u.user_id
        JOIN registrations r ON v.volunteer_id = r.user_id
        WHERE r.event_id = %s
    """, (event_id,))
    applications = cursor.fetchall()

    # Retrieve uploaded resources
    cursor.execute("""
        SELECT resource_id, file_path 
        FROM resources 
        WHERE event_id = %s
    """, (event_id,))
    resources = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('admin/view_event.html', event=event, applications=applications, resources=resources)

@app.route('/api/search_users', methods=['POST'])
def api_search_users():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return jsonify({'error': 'Not authorized'}), 401
    
    data = request.get_json()
    search = data.get('search', '')
    user_type = data.get('user_type', '')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    sql = """
        SELECT 
            u.user_id, 
            u.user_name, 
            u.email, 
            u.user_type, 
            u.registration_date, 
            u.is_disabled,
            v.first_name,
            v.last_name,
            c.organization_name
        FROM users u
        LEFT JOIN volunteers v ON u.user_id = v.volunteer_id
        LEFT JOIN charities c ON u.user_id = c.charity_id
        WHERE u.user_type != 'admin'
    """
    params = []
    
    if search:
        sql += " AND (user_name LIKE %s OR email LIKE %s)"
        params.extend(['%' + search + '%', '%' + search + '%'])
    
    if user_type:
        sql += " AND user_type = %s"
        params.append(user_type)
    
    sql += " ORDER BY registration_date DESC"
    
    cursor.execute(sql, params)
    users = cursor.fetchall()

    for user in users:
        user['registration_date'] = user['registration_date'].strftime('%Y-%m-%d')
    
    cursor.close()
    conn.close()
    
    return jsonify(users)

@app.route('/admin/user_management')
def admin_user_management():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get all users
    cursor.execute("""
        SELECT *, v.first_name, v.last_name, c.organization_name 
        FROM users u
        LEFT JOIN volunteers v ON u.user_id = v.volunteer_id
        LEFT JOIN charities c ON u.user_id = c.charity_id
        WHERE user_type != 'admin' 
        ORDER BY registration_date DESC
    """)
    users = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('admin/user_management.html', users=users)

@app.route('/admin/approve_user/<int:user_id>/<string:status>', methods=['POST'])
def admin_approve_user(user_id, status):
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # For volunteers and charities, we can enable/disable them by updating the is_disabled flag
    if status == 'disable':
        cursor.execute("UPDATE users SET is_disabled = TRUE WHERE user_id = %s AND user_type IN ('volunteer', 'charity')", (user_id,))
    elif status == 'enable':
        cursor.execute("UPDATE users SET is_disabled = FALSE WHERE user_id = %s AND user_type IN ('volunteer', 'charity')", (user_id,))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('User status updated.')
    return redirect(url_for('admin_user_management'))

@app.route('/admin/event_approval')
def admin_event_approval():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get pending events
    cursor.execute("""
        SELECT e.*, c.organization_name 
        FROM events e
        JOIN charities c ON e.charity_id = c.charity_id
        WHERE e.status = 'pending'
        ORDER BY e.creation_date DESC
    """)
    pending_events = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('admin/event_approval.html', pending_events=pending_events)

@app.route('/admin/approve_event/<int:event_id>/<string:status>', methods=['POST'])
def admin_approve_event(event_id, status):
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    # Ensure that the status values are allowed by the database
    if status not in ['pending', 'approved', 'rejected', 'completed']:
        flash('Invalid status.')
        return redirect(url_for('admin_event_approval'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Update event status
    cursor.execute("UPDATE events SET status = %s WHERE event_id = %s", (status, event_id))
    conn.commit()
    
    cursor.close()
    conn.close()
    
    flash('Event status updated successfully.')
    return redirect(url_for('admin_event_approval'))

# API Routes
@app.route('/api/search_events', methods=['POST'])
def search_events():
    if request.is_json:
        data = request.get_json()
        query = data.get('query', '')
        cause = data.get('cause', '')
        location = data.get('location', '')
        date_from = data.get('date_from', '')
        date_to = data.get('date_to', '')
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        sql = """
            SELECT e.*, c.organization_name 
            FROM events e
            JOIN charities c ON e.charity_id = c.charity_id
            WHERE e.status = 'approved' AND e.end_datetime > NOW()
        """
        params = []
        
        if query:
            sql += " AND (e.title LIKE %s OR e.description LIKE %s)"
            params.extend(['%' + query + '%', '%' + query + '%'])
        
        if cause:
            sql += " AND e.cause = %s"
            params.append(cause)
        
        if location:
            sql += " AND e.location LIKE %s"
            params.append('%' + location + '%')
        
        if date_from:
            sql += " AND e.start_datetime >= %s"
            params.append(date_from + ' 00:00:00')
        
        if date_to:
            sql += " AND e.end_datetime <= %s"
            params.append(date_to + ' 23:59:59')
        
        sql += " ORDER BY e.start_datetime"
        
        cursor.execute(sql, params)
        events = cursor.fetchall()
        
        # Format dates for display
        for event in events:
            event['start_datetime'] = format_datetime(event['start_datetime'])
            event['end_datetime'] = format_datetime(event['end_datetime'])
        
        cursor.close()
        conn.close()
        
        return jsonify(events)
    else:
        return jsonify({'error': 'Invalid request format'}), 400

if __name__ == '__main__':
    app.run(debug=True)