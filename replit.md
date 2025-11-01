# StudentSmart - Hiring Platform

## Overview
StudentSmart is a professional hiring platform inspired by Toptal, designed to connect top student talent with exciting internship opportunities. Built with Python Flask and modern web technologies, it provides a comprehensive solution for student recruitment and talent management.

## Recent Changes
- **November 1, 2025**: Production-ready platform completed ✅
  - Implemented **dual authentication** for students (Email/Password + Google OAuth)
  - Built comprehensive admin dashboard with full management controls
  - Created Toptal-inspired professional UI/UX
  - Added **CSRF protection** to all forms across the application
  - Implemented secure password hashing with Werkzeug
  - Built multi-step onboarding system (5 steps total)
  - Added student profile pages with Toptal-style resume display
  - Created complete admin management for students, internships, and applications
  - Implemented audit logging system tracking all admin actions
  - Added state-wise and college-wise analytics with charts
  - Enabled file uploads (profile photos and resumes) with security

## Project Architecture

### Technology Stack
- **Backend**: Python Flask 3.x
- **Database**: SQLite (SQLAlchemy ORM) - Will be migrated to MySQL in production
- **Authentication**: 
  - **Dual authentication for students**: Email/Password OR Google OAuth 2.0 (via Authlib)
  - Username/password for admin users
  - Secure password hashing with Werkzeug
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Image Processing**: Pillow (PIL)
- **Forms**: Flask-WTF with CSRF protection
- **Migrations**: Flask-Migrate

### Key Features

#### For Students:
1. **Dual Authentication** - Sign up/login with Email & Password OR Google OAuth
2. **Multi-step Onboarding** - Comprehensive 5-step profile creation:
   - Personal information (phone, college, location, bio)
   - Education history (degrees, institutions, grades)
   - Work experience (companies, positions, descriptions)
   - Skills & certifications (proficiency levels, credentials)
   - Profile photo and resume upload
3. **Professional Profile Pages** - Toptal-style resume display
4. **Internship Portal** - Browse and apply to opportunities
5. **Application Tracking** - Monitor application status
6. **Dashboard** - Profile completion percentage and activity overview

#### For Admins:
1. **Comprehensive Dashboard** - Analytics and statistics:
   - Total students, applications, pending reviews
   - State-wise distribution charts
   - College-wise statistics
   - Recent activity feed
2. **Student Management**:
   - View all registered students
   - Filter by college name and state
   - Search by name, email, or skills
   - Approve/reject student profiles
   - Feature top students on homepage
3. **Internship Management**:
   - Create new internship postings
   - Edit existing opportunities
   - Activate/deactivate listings
   - Track applications per posting
4. **Application Management**:
   - View all applications
   - Update application status (pending/reviewed/shortlisted/rejected)
   - Add notes to applications
5. **User Management**:
   - Create new admin accounts
   - Manage admin roles (admin/super_admin)
   - Activate/deactivate users
6. **Audit Logs**:
   - Complete tracking of all admin actions
   - Timestamp, IP address, and action details
   - Pagination for historical review

### Database Models
- **User**: Students and admin users (with password_hash field for email/password auth)
- **Profile**: Extended student information
- **Education**: Academic qualifications
- **WorkExperience**: Employment history
- **Skill**: Technical and professional skills
- **Certification**: Credentials and certifications
- **Internship**: Job postings
- **Application**: Student applications to internships
- **AuditLog**: Admin action tracking (timestamp, IP, action, admin)

### File Structure
```
.
├── app.py                  # Main Flask application
├── static/
│   ├── css/
│   │   └── style.css      # Custom Toptal-inspired styling
│   ├── js/
│   ├── images/
│   └── uploads/           # User-uploaded files
│       ├── profile_photos/
│       └── resumes/
├── templates/
│   ├── base.html          # Base template with navigation
│   ├── index.html         # Homepage
│   ├── auth/
│   │   ├── student_register.html  # Email/password registration
│   │   ├── student_login.html     # Dual auth login page
│   │   └── admin_login.html
│   ├── student/           # Student-facing pages
│   │   ├── onboarding_step[1-4].html
│   │   ├── onboarding_complete.html
│   │   ├── dashboard.html
│   │   ├── profile.html
│   │   ├── edit_profile.html
│   │   ├── internships.html
│   │   └── internship_detail.html
│   └── admin/             # Admin panel pages
│       ├── dashboard.html
│       ├── students.html
│       ├── student_detail.html
│       ├── internships.html
│       ├── create_internship.html
│       ├── edit_internship.html
│       ├── applications.html
│       ├── users.html
│       ├── create_user.html
│       └── audit_logs.html
└── studentsmart.db        # SQLite database (auto-created)
```

## User Preferences
- Stack: Python Flask + HTML/CSS/JS
- Database: SQLite (current) → MySQL (future migration)
- Design: Professional, Toptal-inspired aesthetic
- Focus: Clean code, comprehensive admin controls, scalability

## Default Admin Access
**Email**: admin@studentsmart.co.in  
**Password**: admin123

**Important**: Change this password in production!

## Environment Variables Required
- `SESSION_SECRET`: Flask session secret key (set automatically)
- `GOOGLE_OAUTH_CLIENT_ID`: Google OAuth client ID (required for student login)
- `GOOGLE_OAUTH_CLIENT_SECRET`: Google OAuth client secret (required for student login)

## Next Phase Features (Planned)
1. Migrate to MySQL database
2. Email notification system
3. Advanced analytics with CSV/PDF export
4. Bulk email functionality for admins
5. Company/employer portal for external job postings
6. Enhanced search with AI-powered matching

## Running the Project
The project runs automatically on Replit. Access points:
- **Homepage**: Main domain (student-facing)
- **Admin Panel**: /admin/login

## Development Notes
- All admin actions are logged in the audit_logs table
- Student profiles require admin approval before being featured
- File uploads are optimized (images thumbnailed to 500x500px)
- CSRF protection enabled on all forms
- Session-based authentication with Flask-Login
