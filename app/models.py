from datetime import datetime  # <--- datetime ကို ဒီမှာ တန်း import လုပ်ပေးပါ
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db 

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    preferred_language = db.Column(db.String(10), default='en')
    
    profile = db.relationship('UserProfile', backref='user', uselist=False, cascade="all, delete-orphan")
    # Assessment History အတွက် Relationship ထည့်လိုပါက အောက်ပါအတိုင်း ထည့်နိုင်ပါသည် (Optional)
    histories = db.relationship('AssessmentHistory', backref='user', lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class UserProfile(db.Model):
    __tablename__ = 'user_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # 1. Personal Info
    dob = db.Column(db.String(20))
    age = db.Column(db.Integer)            
    region = db.Column(db.String(100))     
    city = db.Column(db.String(100))      
    
    # 2. Education
    education_level = db.Column(db.String(50))
    major = db.Column(db.String(100))
    university = db.Column(db.String(100))
    
    # 3. Career Goals
    target_field = db.Column(db.String(100))
    salary_currency = db.Column(db.String(20)) 
    expected_salary = db.Column(db.Integer)    
    salary_duration = db.Column(db.String(20)) 
    
    # 4. Work Experience
    has_work_experience = db.Column(db.Boolean, default=False)
    work_experience = db.Column(db.JSON) 
    
    # 5. Tags
    skills = db.Column(db.JSON) 
    interests = db.Column(db.JSON)
    work_preferences = db.Column(db.JSON)

class AssessmentHistory(db.Model):
    __tablename__ = 'assessment_histories'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # <--- users.id သို့ ချိတ်ဆက်ထားသည်
    target_field = db.Column(db.String(100), nullable=False)
    ai_result = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
