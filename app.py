from flask import Flask, render_template, redirect, url_for, request, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from authlib.integrations.flask_client import OAuth
from datetime import datetime
from functools import wraps
import os
from PIL import Image

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///studentsmart.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['GOOGLE_CLIENT_ID'] = os.environ.get('GOOGLE_OAUTH_CLIENT_ID')
app.config['GOOGLE_CLIENT_SECRET'] = os.environ.get('GOOGLE_OAUTH_CLIENT_SECRET')
app.config['WTF_CSRF_ENABLED'] = True

db = SQLAlchemy(app)
migrate = Migrate(app, db)
login_manager = LoginManager(app)
login_manager.login_view = 'index'
csrf = CSRFProtect(app)
oauth = OAuth(app)

google = oauth.register(
    name='google',
    client_id=app.config['GOOGLE_CLIENT_ID'],
    client_secret=app.config['GOOGLE_CLIENT_SECRET'],
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    name = db.Column(db.String(150))
    role = db.Column(db.String(20), default='student')
    password_hash = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=True)
    profile_completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    profile = db.relationship('Profile', backref='user', uselist=False, cascade='all, delete-orphan')
    applications = db.relationship('Application', backref='applicant', lazy=True, cascade='all, delete-orphan')

class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    phone = db.Column(db.String(20))
    college = db.Column(db.String(200))
    state = db.Column(db.String(100))
    city = db.Column(db.String(100))
    bio = db.Column(db.Text)
    profile_photo = db.Column(db.String(200))
    resume = db.Column(db.String(200))
    linkedin_url = db.Column(db.String(200))
    github_url = db.Column(db.String(200))
    portfolio_url = db.Column(db.String(200))
    availability = db.Column(db.String(50))
    status = db.Column(db.String(20), default='pending')
    featured = db.Column(db.Boolean, default=False)
    educations = db.relationship('Education', backref='profile', lazy=True, cascade='all, delete-orphan')
    experiences = db.relationship('WorkExperience', backref='profile', lazy=True, cascade='all, delete-orphan')
    skills = db.relationship('Skill', backref='profile', lazy=True, cascade='all, delete-orphan')
    certifications = db.relationship('Certification', backref='profile', lazy=True, cascade='all, delete-orphan')

class Education(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('profile.id'), nullable=False)
    institution = db.Column(db.String(200), nullable=False)
    degree = db.Column(db.String(100))
    field_of_study = db.Column(db.String(100))
    start_date = db.Column(db.String(20))
    end_date = db.Column(db.String(20))
    grade = db.Column(db.String(50))
    description = db.Column(db.Text)

class WorkExperience(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('profile.id'), nullable=False)
    company = db.Column(db.String(200), nullable=False)
    position = db.Column(db.String(100))
    location = db.Column(db.String(100))
    start_date = db.Column(db.String(20))
    end_date = db.Column(db.String(20))
    current = db.Column(db.Boolean, default=False)
    description = db.Column(db.Text)

class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('profile.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    proficiency = db.Column(db.String(50))

class Certification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('profile.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    issuer = db.Column(db.String(200))
    issue_date = db.Column(db.String(20))
    credential_url = db.Column(db.String(300))

class Internship(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    requirements = db.Column(db.Text)
    location = db.Column(db.String(100))
    type = db.Column(db.String(50))
    stipend = db.Column(db.String(100))
    duration = db.Column(db.String(50))
    deadline = db.Column(db.String(20))
    is_active = db.Column(db.Boolean, default=True)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    applications = db.relationship('Application', backref='internship', lazy=True, cascade='all, delete-orphan')

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    internship_id = db.Column(db.Integer, db.ForeignKey('internship.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)

class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    action = db.Column(db.String(200), nullable=False)
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    admin = db.relationship('User', foreign_keys=[admin_id])

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ['admin', 'super_admin']:
            flash('Access denied. Admin privileges required.')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def log_admin_action(action, details=''):
    if current_user.is_authenticated and current_user.role in ['admin', 'super_admin']:
        log = AuditLog(
            admin_id=current_user.id,
            action=action,
            details=details,
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()

@app.route('/')
def index():
    featured_students = Profile.query.filter_by(featured=True, status='approved').limit(12).all()
    active_internships = Internship.query.filter_by(is_active=True).order_by(Internship.created_at.desc()).limit(6).all()
    return render_template('index.html', featured_students=featured_students, internships=active_internships)

@app.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if request.method == 'POST':
        email = request.form.get('email')
        name = request.form.get('name')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match.')
            return redirect(url_for('student_register'))
        
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please login instead.')
            return redirect(url_for('student_login'))
        
        user = User(
            email=email,
            name=name,
            role='student',
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        
        profile = Profile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()
        
        login_user(user)
        flash('Registration successful! Please complete your profile.')
        return redirect(url_for('onboarding_step1'))
    
    return render_template('auth/student_register.html')

@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email, role='student').first()
        if user and user.password_hash and check_password_hash(user.password_hash, password):
            if user.is_active:
                login_user(user)
                if not user.profile_completed:
                    return redirect(url_for('onboarding_step1'))
                return redirect(url_for('student_dashboard'))
            else:
                flash('Your account has been deactivated.')
        else:
            flash('Invalid email or password.')
    
    return render_template('auth/student_login.html')

@app.route('/login/google')
def google_login():
    redirect_uri = url_for('google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/auth/google/callback')
def google_callback():
    token = google.authorize_access_token()
    user_info = token.get('userinfo')
    
    if user_info:
        user = User.query.filter_by(email=user_info['email']).first()
        if not user:
            user = User(
                email=user_info['email'],
                name=user_info.get('name', ''),
                role='student'
            )
            db.session.add(user)
            db.session.commit()
            
            profile = Profile(user_id=user.id)
            db.session.add(profile)
            db.session.commit()
            
            login_user(user)
            return redirect(url_for('onboarding_step1'))
        else:
            login_user(user)
            if user.role == 'student':
                if not user.profile_completed:
                    return redirect(url_for('onboarding_step1'))
                return redirect(url_for('student_dashboard'))
            else:
                return redirect(url_for('admin_dashboard'))
    
    flash('Authentication failed. Please try again.')
    return redirect(url_for('index'))

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and user.role in ['admin', 'super_admin'] and check_password_hash(user.password_hash, password):
            if user.is_active:
                login_user(user)
                log_admin_action('Admin Login', f'Admin {user.name} logged in')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Your account has been deactivated.')
        else:
            flash('Invalid email or password.')
    
    return render_template('auth/admin_login.html')

@app.route('/logout')
@login_required
def logout():
    if current_user.role in ['admin', 'super_admin']:
        log_admin_action('Admin Logout', f'Admin {current_user.name} logged out')
    logout_user()
    return redirect(url_for('index'))

@app.route('/onboarding/step1', methods=['GET', 'POST'])
@login_required
def onboarding_step1():
    if request.method == 'POST':
        session['step1_data'] = {
            'phone': request.form.get('phone'),
            'college': request.form.get('college'),
            'state': request.form.get('state'),
            'city': request.form.get('city'),
            'bio': request.form.get('bio'),
            'linkedin_url': request.form.get('linkedin_url'),
            'github_url': request.form.get('github_url'),
            'portfolio_url': request.form.get('portfolio_url'),
            'availability': request.form.get('availability')
        }
        return redirect(url_for('onboarding_step2'))
    return render_template('student/onboarding_step1.html')

@app.route('/onboarding/step2', methods=['GET', 'POST'])
@login_required
def onboarding_step2():
    if request.method == 'POST':
        session['step2_data'] = request.form.to_dict(flat=False)
        return redirect(url_for('onboarding_step3'))
    return render_template('student/onboarding_step2.html')

@app.route('/onboarding/step3', methods=['GET', 'POST'])
@login_required
def onboarding_step3():
    if request.method == 'POST':
        session['step3_data'] = request.form.to_dict(flat=False)
        return redirect(url_for('onboarding_step4'))
    return render_template('student/onboarding_step3.html')

@app.route('/onboarding/step4', methods=['GET', 'POST'])
@login_required
def onboarding_step4():
    if request.method == 'POST':
        session['step4_data'] = request.form.to_dict(flat=False)
        return redirect(url_for('onboarding_complete'))
    return render_template('student/onboarding_step4.html')

@app.route('/onboarding/complete', methods=['GET', 'POST'])
@login_required
def onboarding_complete():
    if request.method == 'POST':
        profile = current_user.profile
        
        step1 = session.get('step1_data', {})
        for key, value in step1.items():
            setattr(profile, key, value)
        
        if 'profile_photo' in request.files:
            file = request.files['profile_photo']
            if file and file.filename:
                filename = secure_filename(f"{current_user.id}_{file.filename}")
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'profile_photos', filename)
                file.save(filepath)
                
                img = Image.open(filepath)
                img.thumbnail((500, 500))
                img.save(filepath)
                profile.profile_photo = f"uploads/profile_photos/{filename}"
        
        if 'resume' in request.files:
            file = request.files['resume']
            if file and file.filename:
                filename = secure_filename(f"{current_user.id}_{file.filename}")
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'resumes', filename)
                file.save(filepath)
                profile.resume = f"uploads/resumes/{filename}"
        
        step2 = session.get('step2_data', {})
        if 'institution[]' in step2:
            for i in range(len(step2['institution[]'])):
                edu = Education(
                    profile_id=profile.id,
                    institution=step2['institution[]'][i],
                    degree=step2.get('degree[]', [''])[i],
                    field_of_study=step2.get('field_of_study[]', [''])[i],
                    start_date=step2.get('edu_start_date[]', [''])[i],
                    end_date=step2.get('edu_end_date[]', [''])[i],
                    grade=step2.get('grade[]', [''])[i]
                )
                db.session.add(edu)
        
        step3 = session.get('step3_data', {})
        if 'company[]' in step3:
            for i in range(len(step3['company[]'])):
                exp = WorkExperience(
                    profile_id=profile.id,
                    company=step3['company[]'][i],
                    position=step3.get('position[]', [''])[i],
                    location=step3.get('exp_location[]', [''])[i],
                    start_date=step3.get('exp_start_date[]', [''])[i],
                    end_date=step3.get('exp_end_date[]', [''])[i],
                    description=step3.get('exp_description[]', [''])[i]
                )
                db.session.add(exp)
        
        step4 = session.get('step4_data', {})
        if 'skill_name[]' in step4:
            for i in range(len(step4['skill_name[]'])):
                skill = Skill(
                    profile_id=profile.id,
                    name=step4['skill_name[]'][i],
                    proficiency=step4.get('proficiency[]', [''])[i]
                )
                db.session.add(skill)
        
        if 'cert_name[]' in step4:
            for i in range(len(step4['cert_name[]'])):
                cert = Certification(
                    profile_id=profile.id,
                    name=step4['cert_name[]'][i],
                    issuer=step4.get('cert_issuer[]', [''])[i],
                    issue_date=step4.get('cert_date[]', [''])[i],
                    credential_url=step4.get('cert_url[]', [''])[i]
                )
                db.session.add(cert)
        
        current_user.profile_completed = True
        db.session.commit()
        
        session.pop('step1_data', None)
        session.pop('step2_data', None)
        session.pop('step3_data', None)
        session.pop('step4_data', None)
        
        flash('Profile completed successfully!')
        return redirect(url_for('student_dashboard'))
    
    return render_template('student/onboarding_complete.html')

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'student':
        return redirect(url_for('admin_dashboard'))
    
    applications = Application.query.filter_by(student_id=current_user.id).order_by(Application.applied_at.desc()).all()
    profile_completion = calculate_profile_completion(current_user.profile)
    
    return render_template('student/dashboard.html', applications=applications, profile_completion=profile_completion)

@app.route('/student/profile/<int:user_id>')
def student_profile(user_id):
    user = User.query.get_or_404(user_id)
    if user.role != 'student':
        flash('Profile not found.')
        return redirect(url_for('index'))
    
    return render_template('student/profile.html', student=user)

@app.route('/student/edit-profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if current_user.role != 'student':
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        profile = current_user.profile
        profile.phone = request.form.get('phone')
        profile.college = request.form.get('college')
        profile.state = request.form.get('state')
        profile.city = request.form.get('city')
        profile.bio = request.form.get('bio')
        profile.linkedin_url = request.form.get('linkedin_url')
        profile.github_url = request.form.get('github_url')
        profile.portfolio_url = request.form.get('portfolio_url')
        profile.availability = request.form.get('availability')
        
        if 'profile_photo' in request.files:
            file = request.files['profile_photo']
            if file and file.filename:
                filename = secure_filename(f"{current_user.id}_{file.filename}")
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'profile_photos', filename)
                file.save(filepath)
                
                img = Image.open(filepath)
                img.thumbnail((500, 500))
                img.save(filepath)
                profile.profile_photo = f"uploads/profile_photos/{filename}"
        
        db.session.commit()
        flash('Profile updated successfully!')
        return redirect(url_for('student_dashboard'))
    
    return render_template('student/edit_profile.html')

@app.route('/internships')
def internships():
    active_internships = Internship.query.filter_by(is_active=True).order_by(Internship.created_at.desc()).all()
    return render_template('student/internships.html', internships=active_internships)

@app.route('/internship/<int:id>')
def internship_detail(id):
    internship = Internship.query.get_or_404(id)
    has_applied = False
    if current_user.is_authenticated:
        has_applied = Application.query.filter_by(student_id=current_user.id, internship_id=id).first() is not None
    return render_template('student/internship_detail.html', internship=internship, has_applied=has_applied)

@app.route('/apply/<int:internship_id>', methods=['POST'])
@login_required
def apply_internship(internship_id):
    if current_user.role != 'student':
        flash('Only students can apply for internships.')
        return redirect(url_for('internships'))
    
    if not current_user.profile_completed:
        flash('Please complete your profile before applying.')
        return redirect(url_for('onboarding_step1'))
    
    existing_app = Application.query.filter_by(student_id=current_user.id, internship_id=internship_id).first()
    if existing_app:
        flash('You have already applied for this internship.')
        return redirect(url_for('internship_detail', id=internship_id))
    
    application = Application(
        student_id=current_user.id,
        internship_id=internship_id,
        status='pending'
    )
    db.session.add(application)
    db.session.commit()
    
    flash('Application submitted successfully!')
    return redirect(url_for('student_dashboard'))

@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    total_students = User.query.filter_by(role='student').count()
    total_applications = Application.query.count()
    pending_profiles = Profile.query.filter_by(status='pending').count()
    active_internships = Internship.query.filter_by(is_active=True).count()
    
    state_stats = db.session.query(Profile.state, db.func.count(Profile.id)).group_by(Profile.state).all()
    college_stats = db.session.query(Profile.college, db.func.count(Profile.id)).group_by(Profile.college).order_by(db.func.count(Profile.id).desc()).limit(10).all()
    recent_logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(20).all()
    
    return render_template('admin/dashboard.html',
                         total_students=total_students,
                         total_applications=total_applications,
                         pending_profiles=pending_profiles,
                         active_internships=active_internships,
                         state_stats=state_stats,
                         college_stats=college_stats,
                         recent_logs=recent_logs)

@app.route('/admin/students')
@login_required
@admin_required
def admin_students():
    college_filter = request.args.get('college', '')
    state_filter = request.args.get('state', '')
    search_query = request.args.get('search', '')
    
    query = User.query.filter_by(role='student').join(Profile)
    
    if college_filter:
        query = query.filter(Profile.college.ilike(f'%{college_filter}%'))
    if state_filter:
        query = query.filter(Profile.state.ilike(f'%{state_filter}%'))
    if search_query:
        query = query.filter(
            db.or_(
                User.name.ilike(f'%{search_query}%'),
                User.email.ilike(f'%{search_query}%')
            )
        )
    
    students = query.order_by(User.created_at.desc()).all()
    colleges = db.session.query(Profile.college).distinct().filter(Profile.college != None).all()
    states = db.session.query(Profile.state).distinct().filter(Profile.state != None).all()
    
    return render_template('admin/students.html', 
                         students=students, 
                         colleges=[c[0] for c in colleges],
                         states=[s[0] for s in states])

@app.route('/admin/student/<int:id>')
@login_required
@admin_required
def admin_student_detail(id):
    user = User.query.get_or_404(id)
    if user.role != 'student':
        flash('User not found.')
        return redirect(url_for('admin_students'))
    
    return render_template('admin/student_detail.html', student=user)

@app.route('/admin/student/<int:id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_student(id):
    user = User.query.get_or_404(id)
    user.profile.status = 'approved'
    db.session.commit()
    
    log_admin_action('Approve Student', f'Approved student: {user.name} ({user.email})')
    flash(f'Student {user.name} has been approved.')
    return redirect(url_for('admin_student_detail', id=id))

@app.route('/admin/student/<int:id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_student(id):
    user = User.query.get_or_404(id)
    user.profile.status = 'rejected'
    db.session.commit()
    
    log_admin_action('Reject Student', f'Rejected student: {user.name} ({user.email})')
    flash(f'Student {user.name} has been rejected.')
    return redirect(url_for('admin_student_detail', id=id))

@app.route('/admin/student/<int:id>/feature', methods=['POST'])
@login_required
@admin_required
def toggle_featured(id):
    user = User.query.get_or_404(id)
    user.profile.featured = not user.profile.featured
    db.session.commit()
    
    action = 'Featured' if user.profile.featured else 'Unfeatured'
    log_admin_action(f'{action} Student', f'{action} student: {user.name} ({user.email})')
    flash(f'Student {user.name} has been {action.lower()}.')
    return redirect(url_for('admin_student_detail', id=id))

@app.route('/admin/internships')
@login_required
@admin_required
def admin_internships():
    internships = Internship.query.order_by(Internship.created_at.desc()).all()
    return render_template('admin/internships.html', internships=internships)

@app.route('/admin/internship/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_internship():
    if request.method == 'POST':
        internship = Internship(
            title=request.form.get('title'),
            company=request.form.get('company'),
            description=request.form.get('description'),
            requirements=request.form.get('requirements'),
            location=request.form.get('location'),
            type=request.form.get('type'),
            stipend=request.form.get('stipend'),
            duration=request.form.get('duration'),
            deadline=request.form.get('deadline'),
            created_by=current_user.id
        )
        db.session.add(internship)
        db.session.commit()
        
        log_admin_action('Create Internship', f'Created internship: {internship.title} at {internship.company}')
        flash('Internship created successfully!')
        return redirect(url_for('admin_internships'))
    
    return render_template('admin/create_internship.html')

@app.route('/admin/internship/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_internship(id):
    internship = Internship.query.get_or_404(id)
    
    if request.method == 'POST':
        internship.title = request.form.get('title')
        internship.company = request.form.get('company')
        internship.description = request.form.get('description')
        internship.requirements = request.form.get('requirements')
        internship.location = request.form.get('location')
        internship.type = request.form.get('type')
        internship.stipend = request.form.get('stipend')
        internship.duration = request.form.get('duration')
        internship.deadline = request.form.get('deadline')
        db.session.commit()
        
        log_admin_action('Edit Internship', f'Edited internship: {internship.title} at {internship.company}')
        flash('Internship updated successfully!')
        return redirect(url_for('admin_internships'))
    
    return render_template('admin/edit_internship.html', internship=internship)

@app.route('/admin/internship/<int:id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_internship(id):
    internship = Internship.query.get_or_404(id)
    internship.is_active = not internship.is_active
    db.session.commit()
    
    status = 'activated' if internship.is_active else 'deactivated'
    log_admin_action('Toggle Internship', f'{status.capitalize()} internship: {internship.title}')
    flash(f'Internship {status}!')
    return redirect(url_for('admin_internships'))

@app.route('/admin/internship/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_internship(id):
    internship = Internship.query.get_or_404(id)
    title = internship.title
    db.session.delete(internship)
    db.session.commit()
    
    log_admin_action('Delete Internship', f'Deleted internship: {title}')
    flash('Internship deleted successfully!')
    return redirect(url_for('admin_internships'))

@app.route('/admin/applications')
@login_required
@admin_required
def admin_applications():
    applications = Application.query.order_by(Application.applied_at.desc()).all()
    return render_template('admin/applications.html', applications=applications)

@app.route('/admin/application/<int:id>/status', methods=['POST'])
@login_required
@admin_required
def update_application_status(id):
    application = Application.query.get_or_404(id)
    new_status = request.form.get('status')
    application.status = new_status
    application.notes = request.form.get('notes', '')
    db.session.commit()
    
    log_admin_action('Update Application Status', 
                    f'Updated application #{id} status to {new_status} for student {application.applicant.name}')
    flash('Application status updated!')
    return redirect(url_for('admin_applications'))

@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    admins = User.query.filter(User.role.in_(['admin', 'super_admin'])).all()
    return render_template('admin/users.html', admins=admins)

@app.route('/admin/user/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_admin_user():
    if request.method == 'POST':
        email = request.form.get('email')
        name = request.form.get('name')
        password = request.form.get('password')
        role = request.form.get('role', 'admin')
        
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('User with this email already exists.')
            return redirect(url_for('create_admin_user'))
        
        user = User(
            email=email,
            name=name,
            role=role,
            password_hash=generate_password_hash(password),
            profile_completed=True
        )
        db.session.add(user)
        db.session.commit()
        
        log_admin_action('Create User', f'Created {role} user: {name} ({email})')
        flash(f'{role.capitalize()} user created successfully!')
        return redirect(url_for('admin_users'))
    
    return render_template('admin/create_user.html')

@app.route('/admin/user/<int:id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_user(id):
    user = User.query.get_or_404(id)
    if user.id == current_user.id:
        flash('You cannot deactivate your own account.')
        return redirect(url_for('admin_users'))
    
    user.is_active = not user.is_active
    db.session.commit()
    
    status = 'activated' if user.is_active else 'deactivated'
    log_admin_action('Toggle User', f'{status.capitalize()} user: {user.name} ({user.email})')
    flash(f'User {status}!')
    return redirect(url_for('admin_users'))

@app.route('/admin/audit-logs')
@login_required
@admin_required
def audit_logs():
    page = request.args.get('page', 1, type=int)
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).paginate(page=page, per_page=50, error_out=False)
    return render_template('admin/audit_logs.html', logs=logs)

def calculate_profile_completion(profile):
    if not profile:
        return 0
    
    total_fields = 15
    filled_fields = 0
    
    if profile.phone: filled_fields += 1
    if profile.college: filled_fields += 1
    if profile.state: filled_fields += 1
    if profile.bio: filled_fields += 1
    if profile.profile_photo: filled_fields += 1
    if profile.resume: filled_fields += 1
    if profile.linkedin_url: filled_fields += 1
    if profile.availability: filled_fields += 1
    if profile.educations: filled_fields += 2
    if profile.experiences: filled_fields += 2
    if profile.skills: filled_fields += 2
    if profile.certifications: filled_fields += 1
    
    return int((filled_fields / total_fields) * 100)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        admin = User.query.filter_by(email='admin@studentsmart.co.in').first()
        if not admin:
            admin = User(
                email='admin@studentsmart.co.in',
                name='Admin User',
                role='super_admin',
                password_hash=generate_password_hash('admin123'),
                profile_completed=True,
                is_active=True
            )
            db.session.add(admin)
            db.session.commit()
            print('Default admin created: admin@studentsmart.co.in / admin123')
    
    app.run(host='0.0.0.0', port=5000, debug=True)
