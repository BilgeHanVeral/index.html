#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
İnsan Kaynakları Test Yönetim Sistemi
Kurumsal ve Bireysel Yetkinlik Değerlendirme Platformu
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
import json
from enum import Enum

# Template filter for JSON parsing
def from_json(value):
    if isinstance(value, str):
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return {}
    return value or {}

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hr_assessment.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Register template filter
app.jinja_env.filters['from_json'] = from_json

# Enums
class UserRole(Enum):
    SUPER_ADMIN = 'super_admin'
    CORPORATE_ADMIN = 'corporate_admin'
    INDIVIDUAL = 'individual'
    EMPLOYEE = 'employee'

class TestType(Enum):
    MULTIPLE_CHOICE = 'multiple_choice'
    FILL_BLANK = 'fill_blank'
    YES_NO = 'yes_no'
    CASE_STUDY = 'case_study'

class DifficultyLevel(Enum):
    BEGINNER = 'beginner'
    INTERMEDIATE = 'intermediate'
    ADVANCED = 'advanced'
    EXPERT = 'expert'

# Database Models
class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(200), nullable=False)
    sector = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    users = db.relationship('User', backref='company', lazy=True)
    tests = db.relationship('Test', backref='company', lazy=True)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    full_name = db.Column(db.String(200), nullable=False)
    role = db.Column(db.Enum(UserRole), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=True)
    department = db.Column(db.String(100), nullable=True)
    position = db.Column(db.String(100), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    created_tests = db.relationship('Test', backref='creator', lazy=True)
    test_results = db.relationship('TestResult', backref='user', lazy=True)

class Sector(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)

class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)

class Position(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'), nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    
    department = db.relationship('Department', backref='positions')

class Test(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    sector_id = db.Column(db.Integer, db.ForeignKey('sector.id'), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'), nullable=False)
    position_id = db.Column(db.Integer, db.ForeignKey('position.id'), nullable=False)
    difficulty_level = db.Column(db.Enum(DifficultyLevel), nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    passing_score = db.Column(db.Integer, default=60)
    is_active = db.Column(db.Boolean, default=True)
    is_public = db.Column(db.Boolean, default=False)
    publish_date = db.Column(db.DateTime, default=datetime.utcnow)
    expiry_date = db.Column(db.DateTime)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    sector = db.relationship('Sector', backref='tests')
    department = db.relationship('Department', backref='tests')
    position = db.relationship('Position', backref='tests')
    questions = db.relationship('Question', backref='test', lazy=True, cascade='all, delete-orphan')
    test_results = db.relationship('TestResult', backref='test', lazy=True)

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    test_id = db.Column(db.Integer, db.ForeignKey('test.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.Enum(TestType), nullable=False)
    options = db.Column(db.Text)  # JSON string for options
    correct_answer = db.Column(db.String(500), nullable=False)
    points = db.Column(db.Integer, default=1)
    explanation = db.Column(db.Text)
    order_index = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)

class TestResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    test_id = db.Column(db.Integer, db.ForeignKey('test.id'), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    correct_answers = db.Column(db.Integer, nullable=False)
    percentage = db.Column(db.Float, nullable=False)
    time_taken_minutes = db.Column(db.Integer)
    started_at = db.Column(db.DateTime, nullable=False)
    completed_at = db.Column(db.DateTime, nullable=False)
    answers = db.Column(db.Text)  # JSON string of user answers
    
    @property
    def competency_level(self):
        if self.percentage >= 90:
            return "Çok Yetkin"
        elif self.percentage >= 70:
            return "Yetkin"
        elif self.percentage >= 60:
            return "Beklenen"
        elif self.percentage >= 50:
            return "Az Yetkin"
        else:
            return "Çok Az Yetkin"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    """Ana sayfa"""
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Kayıt sayfası - Kurumsal ve Bireysel"""
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        # Ortak alanlar
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        full_name = data.get('full_name')
        user_type = data.get('user_type')  # 'corporate' or 'individual'
        
        # Validation
        if User.query.filter_by(username=username).first():
            return jsonify({'error': 'Kullanıcı adı zaten kullanımda'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'E-posta adresi zaten kullanımda'}), 400
        
        company = None
        if user_type == 'corporate':
            # Kurumsal kayıt
            company_name = data.get('company_name')
            sector = data.get('sector')
            department = data.get('department')
            
            # Şirket oluştur
            company = Company(
                company_name=company_name,
                sector=sector,
                department=department
            )
            db.session.add(company)
            db.session.flush()  # ID almak için
            
            role = UserRole.CORPORATE_ADMIN
        else:
            # Bireysel kayıt
            role = UserRole.INDIVIDUAL
            company_code = data.get('company_code')
            if company_code:
                company = Company.query.filter_by(id=company_code).first()
        
        # Kullanıcı oluştur
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            full_name=full_name,
            role=role,
            company_id=company.id if company else None,
            department=data.get('department'),
            position=data.get('position')
        )
        
        db.session.add(user)
        db.session.commit()
        
        if request.is_json:
            return jsonify({'message': 'Kayıt başarılı', 'redirect': url_for('login')})
        else:
            flash('Kayıt başarılı! Giriş yapabilirsiniz.', 'success')
            return redirect(url_for('login'))
    
    # GET request
    sectors = Sector.query.filter_by(is_active=True).all()
    departments = Department.query.filter_by(is_active=True).all()
    return render_template('register.html', sectors=sectors, departments=departments)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Giriş sayfası"""
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        username = data.get('username')
        password = data.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            if not user.is_active:
                return jsonify({'error': 'Hesabınız devre dışı bırakılmış'}), 401
            
            login_user(user)
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            # Role based redirect
            if user.role == UserRole.SUPER_ADMIN:
                redirect_url = url_for('admin_dashboard')
            elif user.role == UserRole.CORPORATE_ADMIN:
                redirect_url = url_for('corporate_dashboard')
            else:
                redirect_url = url_for('user_dashboard')
            
            if request.is_json:
                return jsonify({'message': 'Giriş başarılı', 'redirect': redirect_url})
            else:
                return redirect(redirect_url)
        else:
            error_msg = 'Kullanıcı adı veya şifre hatalı'
            if request.is_json:
                return jsonify({'error': error_msg}), 401
            else:
                flash(error_msg, 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """Çıkış"""
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Ana dashboard - role based redirect"""
    if current_user.role == UserRole.SUPER_ADMIN:
        return redirect(url_for('admin_dashboard'))
    elif current_user.role == UserRole.CORPORATE_ADMIN:
        return redirect(url_for('corporate_dashboard'))
    else:
        return redirect(url_for('user_dashboard'))

@app.route('/admin')
@login_required
def admin_dashboard():
    """Süper Admin Dashboard"""
    if current_user.role != UserRole.SUPER_ADMIN:
        flash('Bu sayfaya erişim yetkiniz yok', 'error')
        return redirect(url_for('dashboard'))
    
    # İstatistikler
    total_companies = Company.query.count()
    total_users = User.query.count()
    total_tests = Test.query.count()
    total_results = TestResult.query.count()
    
    recent_companies = Company.query.order_by(Company.created_at.desc()).limit(5).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()
    
    return render_template('admin/dashboard.html',
                         total_companies=total_companies,
                         total_users=total_users,
                         total_tests=total_tests,
                         total_results=total_results,
                         recent_companies=recent_companies,
                         recent_users=recent_users)

@app.route('/corporate')
@login_required
def corporate_dashboard():
    """Kurumsal Admin Dashboard"""
    if current_user.role != UserRole.CORPORATE_ADMIN:
        flash('Bu sayfaya erişim yetkiniz yok', 'error')
        return redirect(url_for('dashboard'))
    
    # Şirket istatistikleri
    company_users = User.query.filter_by(company_id=current_user.company_id).count()
    company_tests = Test.query.filter_by(company_id=current_user.company_id).count()
    company_results = TestResult.query.join(Test).filter(Test.company_id == current_user.company_id).count()
    
    recent_tests = Test.query.filter_by(company_id=current_user.company_id).order_by(Test.created_at.desc()).limit(5).all()
    recent_results = TestResult.query.join(Test).filter(Test.company_id == current_user.company_id).order_by(TestResult.completed_at.desc()).limit(10).all()
    
    return render_template('corporate/dashboard.html',
                         company_users=company_users,
                         company_tests=company_tests,
                         company_results=company_results,
                         recent_tests=recent_tests,
                         recent_results=recent_results)

@app.route('/user')
@login_required
def user_dashboard():
    """Kullanıcı Dashboard"""
    # Kullanıcının testleri
    if current_user.company_id:
        available_tests = Test.query.filter_by(company_id=current_user.company_id, is_active=True).all()
    else:
        available_tests = Test.query.filter_by(is_public=True, is_active=True).all()
    
    user_results = TestResult.query.filter_by(user_id=current_user.id).order_by(TestResult.completed_at.desc()).all()
    
    return render_template('user/dashboard.html',
                         available_tests=available_tests,
                         user_results=user_results)

# Test Management Routes
@app.route('/test/create', methods=['GET', 'POST'])
@login_required
def create_test():
    """Test oluşturma sayfası"""
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.CORPORATE_ADMIN]:
        flash('Bu sayfaya erişim yetkiniz yok', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        # Test bilgileri
        title = data.get('title')
        description = data.get('description')
        sector_id = data.get('sector_id')
        department_id = data.get('department_id')
        position_id = data.get('position_id')
        difficulty_level = data.get('difficulty_level')
        duration_minutes = int(data.get('duration_minutes', 60))
        passing_score = int(data.get('passing_score', 60))
        is_public = data.get('is_public', 'false').lower() == 'true'
        expiry_days = data.get('expiry_days')
        
        # Validation
        if not all([title, sector_id, department_id, position_id, difficulty_level]):
            return jsonify({'error': 'Tüm zorunlu alanları doldurun'}), 400
        
        # Expiry date calculation
        expiry_date = None
        if expiry_days:
            expiry_date = datetime.utcnow() + timedelta(days=int(expiry_days))
        
        # Test oluştur
        test = Test(
            title=title,
            description=description,
            sector_id=sector_id,
            department_id=department_id,
            position_id=position_id,
            difficulty_level=DifficultyLevel(difficulty_level),
            duration_minutes=duration_minutes,
            passing_score=passing_score,
            is_public=is_public,
            expiry_date=expiry_date,
            created_by=current_user.id,
            company_id=current_user.company_id if current_user.role == UserRole.CORPORATE_ADMIN else None,
            total_questions=0  # Will be updated when questions are added
        )
        
        db.session.add(test)
        db.session.flush()  # Get test ID
        
        # Sorular
        questions_data = data.get('questions', [])
        if isinstance(questions_data, str):
            questions_data = json.loads(questions_data)
        
        for i, q_data in enumerate(questions_data):
            question = Question(
                test_id=test.id,
                question_text=q_data.get('question_text'),
                question_type=TestType(q_data.get('question_type')),
                options=json.dumps(q_data.get('options', {})) if q_data.get('options') else None,
                correct_answer=q_data.get('correct_answer'),
                points=int(q_data.get('points', 1)),
                explanation=q_data.get('explanation'),
                order_index=i + 1
            )
            db.session.add(question)
        
        # Update total questions
        test.total_questions = len(questions_data)
        
        db.session.commit()
        
        if request.is_json:
            return jsonify({
                'message': 'Test başarıyla oluşturuldu',
                'test_id': test.id,
                'redirect': url_for('view_test', test_id=test.id)
            })
        else:
            flash('Test başarıyla oluşturuldu', 'success')
            return redirect(url_for('view_test', test_id=test.id))
    
    # GET request
    sectors = Sector.query.filter_by(is_active=True).all()
    departments = Department.query.filter_by(is_active=True).all()
    return render_template('test/create.html', sectors=sectors, departments=departments)

@app.route('/test/<int:test_id>')
@login_required
def view_test(test_id):
    """Test görüntüleme sayfası"""
    test = Test.query.get_or_404(test_id)
    
    # Yetki kontrolü
    if current_user.role == UserRole.CORPORATE_ADMIN:
        if test.company_id != current_user.company_id:
            flash('Bu teste erişim yetkiniz yok', 'error')
            return redirect(url_for('dashboard'))
    elif current_user.role not in [UserRole.SUPER_ADMIN]:
        if not test.is_public and test.company_id != current_user.company_id:
            flash('Bu teste erişim yetkiniz yok', 'error')
            return redirect(url_for('dashboard'))
    
    questions = Question.query.filter_by(test_id=test_id, is_active=True).order_by(Question.order_index).all()
    
    # Kullanıcının bu testi daha önce çözüp çözmediğini kontrol et
    user_result = None
    if current_user.role in [UserRole.INDIVIDUAL, UserRole.EMPLOYEE]:
        user_result = TestResult.query.filter_by(user_id=current_user.id, test_id=test_id).first()
    
    return render_template('test/view.html', test=test, questions=questions, user_result=user_result)

@app.route('/test/<int:test_id>/start', methods=['POST'])
@login_required
def start_test(test_id):
    """Test başlatma"""
    test = Test.query.get_or_404(test_id)
    
    # Yetki kontrolü
    if current_user.role in [UserRole.SUPER_ADMIN, UserRole.CORPORATE_ADMIN]:
        pass  # Admin'ler tüm testlere erişebilir
    elif test.company_id and current_user.company_id != test.company_id:
        return jsonify({'error': 'Bu teste erişim yetkiniz yok'}), 403
    elif not test.is_public and not test.company_id:
        return jsonify({'error': 'Bu test özel bir testtir'}), 403
    
    # Daha önce çözülmüş mü kontrol et
    existing_result = TestResult.query.filter_by(user_id=current_user.id, test_id=test_id).first()
    if existing_result:
        return jsonify({'error': 'Bu testi zaten çözdünüz'}), 400
    
    # Test aktif mi kontrol et
    if not test.is_active:
        return jsonify({'error': 'Bu test artık aktif değil'}), 400
    
    # Test süresi dolmuş mu kontrol et
    if test.expiry_date and test.expiry_date < datetime.utcnow():
        return jsonify({'error': 'Bu testin süresi dolmuş'}), 400
    
    # Session'a test başlangıç bilgilerini kaydet
    session[f'test_{test_id}_start_time'] = datetime.utcnow().isoformat()
    session[f'test_{test_id}_user_answers'] = {}
    
    return jsonify({
        'message': 'Test başlatıldı',
        'redirect': url_for('take_test', test_id=test_id)
    })

@app.route('/test/<int:test_id>/take')
@login_required
def take_test(test_id):
    """Test çözme sayfası"""
    test = Test.query.get_or_404(test_id)
    
    # Test başlatılmış mı kontrol et
    start_time_str = session.get(f'test_{test_id}_start_time')
    if not start_time_str:
        flash('Test başlatılmamış', 'error')
        return redirect(url_for('view_test', test_id=test_id))
    
    start_time = datetime.fromisoformat(start_time_str)
    elapsed_minutes = (datetime.utcnow() - start_time).total_seconds() / 60
    
    # Süre kontrolü
    if elapsed_minutes > test.duration_minutes:
        flash('Test süresi dolmuş', 'error')
        return redirect(url_for('submit_test', test_id=test_id))
    
    questions = Question.query.filter_by(test_id=test_id, is_active=True).order_by(Question.order_index).all()
    user_answers = session.get(f'test_{test_id}_user_answers', {})
    
    remaining_minutes = test.duration_minutes - elapsed_minutes
    
    return render_template('test/take.html', 
                         test=test, 
                         questions=questions, 
                         user_answers=user_answers,
                         remaining_minutes=max(0, remaining_minutes))

@app.route('/test/<int:test_id>/submit', methods=['POST'])
@login_required
def submit_test(test_id):
    """Test sonuçlarını kaydet"""
    test = Test.query.get_or_404(test_id)
    
    # Test başlatılmış mı kontrol et
    start_time_str = session.get(f'test_{test_id}_start_time')
    if not start_time_str:
        return jsonify({'error': 'Test başlatılmamış'}), 400
    
    start_time = datetime.fromisoformat(start_time_str)
    completion_time = datetime.utcnow()
    elapsed_minutes = (completion_time - start_time).total_seconds() / 60
    
    # Cevapları al
    if request.is_json:
        answers = request.json.get('answers', {})
    else:
        answers = session.get(f'test_{test_id}_user_answers', {})
        # Form'dan gelen cevapları da ekle
        for key, value in request.form.items():
            if key.startswith('question_'):
                question_id = key.replace('question_', '')
                answers[question_id] = value
    
    # Skorlama
    questions = Question.query.filter_by(test_id=test_id, is_active=True).all()
    total_points = sum(q.points for q in questions)
    earned_points = 0
    correct_count = 0
    
    for question in questions:
        user_answer = answers.get(str(question.id))
        if user_answer and str(user_answer).strip().lower() == str(question.correct_answer).strip().lower():
            earned_points += question.points
            correct_count += 1
    
    # Yüzde hesaplama
    percentage = (earned_points / total_points * 100) if total_points > 0 else 0
    
    # Sonucu kaydet
    result = TestResult(
        user_id=current_user.id,
        test_id=test_id,
        score=earned_points,
        total_questions=len(questions),
        correct_answers=correct_count,
        percentage=percentage,
        time_taken_minutes=int(elapsed_minutes),
        started_at=start_time,
        completed_at=completion_time,
        answers=json.dumps(answers)
    )
    
    db.session.add(result)
    db.session.commit()
    
    # Session'ı temizle
    session.pop(f'test_{test_id}_start_time', None)
    session.pop(f'test_{test_id}_user_answers', None)
    
    if request.is_json:
        return jsonify({
            'message': 'Test başarıyla tamamlandı',
            'result_id': result.id,
            'redirect': url_for('test_result', result_id=result.id)
        })
    else:
        flash('Test başarıyla tamamlandı', 'success')
        return redirect(url_for('test_result', result_id=result.id))

@app.route('/test/result/<int:result_id>')
@login_required
def test_result(result_id):
    """Test sonucu görüntüleme"""
    result = TestResult.query.get_or_404(result_id)
    
    # Yetki kontrolü
    if current_user.role == UserRole.SUPER_ADMIN:
        pass  # Süper admin tüm sonuçları görebilir
    elif current_user.role == UserRole.CORPORATE_ADMIN:
        if result.test.company_id != current_user.company_id:
            flash('Bu sonuca erişim yetkiniz yok', 'error')
            return redirect(url_for('dashboard'))
    else:
        if result.user_id != current_user.id:
            flash('Bu sonuca erişim yetkiniz yok', 'error')
            return redirect(url_for('dashboard'))
    
    questions = Question.query.filter_by(test_id=result.test_id, is_active=True).order_by(Question.order_index).all()
    user_answers = json.loads(result.answers) if result.answers else {}
    
    return render_template('test/result.html', result=result, questions=questions, user_answers=user_answers)

# API Routes
@app.route('/api/sectors')
def api_sectors():
    """Sektör listesi API"""
    sectors = Sector.query.filter_by(is_active=True).all()
    return jsonify([{'id': s.id, 'name': s.name} for s in sectors])

@app.route('/api/departments')
def api_departments():
    """Departman listesi API"""
    departments = Department.query.filter_by(is_active=True).all()
    return jsonify([{'id': d.id, 'name': d.name} for d in departments])

@app.route('/api/positions/<int:department_id>')
def api_positions(department_id):
    """Departmana göre pozisyon listesi API"""
    positions = Position.query.filter_by(department_id=department_id, is_active=True).all()
    return jsonify([{'id': p.id, 'name': p.name} for p in positions])

@app.route('/api/test/<int:test_id>/save-answer', methods=['POST'])
@login_required
def save_test_answer(test_id):
    """Test cevabını kaydet (AJAX)"""
    data = request.get_json()
    question_id = data.get('question_id')
    answer = data.get('answer')
    
    if not session.get(f'test_{test_id}_start_time'):
        return jsonify({'error': 'Test başlatılmamış'}), 400
    
    # Session'a cevabı kaydet
    answers_key = f'test_{test_id}_user_answers'
    if answers_key not in session:
        session[answers_key] = {}
    
    session[answers_key][str(question_id)] = answer
    session.modified = True
    
    return jsonify({'message': 'Cevap kaydedildi'})

@app.route('/api/generate-questions', methods=['POST'])
@login_required
def generate_questions():
    """AI ile soru üretme (placeholder)"""
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.CORPORATE_ADMIN]:
        return jsonify({'error': 'Yetkiniz yok'}), 403
    
    data = request.get_json()
    topic = data.get('topic')
    count = int(data.get('count', 5))
    difficulty = data.get('difficulty', 'intermediate')
    question_type = data.get('question_type', 'multiple_choice')
    
    # Placeholder - gerçek AI entegrasyonu burada olacak
    sample_questions = [
        {
            'question_text': f'{topic} konusunda örnek soru {i+1}',
            'question_type': question_type,
            'options': {
                'A': f'Seçenek A {i+1}',
                'B': f'Seçenek B {i+1}',
                'C': f'Seçenek C {i+1}',
                'D': f'Seçenek D {i+1}'
            } if question_type == 'multiple_choice' else None,
            'correct_answer': 'A' if question_type == 'multiple_choice' else 'Örnek cevap',
            'explanation': f'Bu sorunun açıklaması {i+1}',
            'points': 1
        }
        for i in range(min(count, 10))
    ]
    
    return jsonify({
        'questions': sample_questions,
        'message': f'{len(sample_questions)} soru oluşturuldu'
    })

def init_database():
    """Veritabanını başlat ve temel verileri ekle"""
    db.create_all()
    
    # Temel sektörler
    if not Sector.query.first():
        sectors = [
            'Bilişim Teknolojileri', 'Finans', 'İnsan Kaynakları', 'Pazarlama',
            'Satış', 'Üretim', 'Lojistik', 'Muhasebe', 'Hukuk', 'Sağlık',
            'Eğitim', 'İnşaat', 'Otomotiv', 'Tekstil', 'Gıda'
        ]
        for sector_name in sectors:
            sector = Sector(name=sector_name)
            db.session.add(sector)
    
    # Temel departmanlar
    if not Department.query.first():
        departments = [
            'İnsan Kaynakları', 'Bilgi İşlem', 'Pazarlama', 'Satış', 'Muhasebe',
            'Finans', 'Üretim', 'Kalite', 'Ar-Ge', 'Hukuk', 'İdari İşler',
            'Güvenlik', 'Teknik', 'Operasyon', 'Strateji'
        ]
        for dept_name in departments:
            dept = Department(name=dept_name)
            db.session.add(dept)
        
        db.session.commit()
        
        # Pozisyonlar
        positions_data = {
            'İnsan Kaynakları': ['İK Uzmanı', 'İK Müdürü', 'İşe Alım Uzmanı', 'Eğitim Uzmanı', 'Bordro Uzmanı'],
            'Bilgi İşlem': ['Yazılım Geliştirici', 'Sistem Yöneticisi', 'Veri Analisti', 'BT Müdürü', 'DevOps Uzmanı'],
            'Pazarlama': ['Pazarlama Uzmanı', 'Dijital Pazarlama Uzmanı', 'Marka Müdürü', 'Pazarlama Müdürü'],
            'Satış': ['Satış Uzmanı', 'Satış Müdürü', 'Bayi Yöneticisi', 'Satış Temsilcisi'],
            'Muhasebe': ['Muhasebe Uzmanı', 'Mali Müşavir', 'Muhasebe Müdürü', 'Finansal Analist']
        }
        
        for dept_name, positions in positions_data.items():
            dept = Department.query.filter_by(name=dept_name).first()
            if dept:
                for pos_name in positions:
                    position = Position(name=pos_name, department_id=dept.id)
                    db.session.add(position)
    
    # Süper admin kullanıcısı
    if not User.query.filter_by(role=UserRole.SUPER_ADMIN).first():
        super_admin = User(
            username='superadmin',
            email='admin@company.com',
            password_hash=generate_password_hash('admin123'),
            full_name='Süper Yönetici',
            role=UserRole.SUPER_ADMIN
        )
        db.session.add(super_admin)
    
    # Örnek hazır testler oluştur
    create_sample_tests()
    
    db.session.commit()

def create_sample_tests():
    """Örnek hazır testleri oluştur"""
    if Test.query.count() > 0:
        return  # Zaten test var
    
    # Süper admin kullanıcısını al
    super_admin = User.query.filter_by(role=UserRole.SUPER_ADMIN).first()
    if not super_admin:
        return
    
    # Gerekli verileri al
    hr_sector = Sector.query.filter_by(name='İnsan Kaynakları').first()
    hr_dept = Department.query.filter_by(name='İnsan Kaynakları').first()
    hr_position = Position.query.filter_by(name='İK Uzmanı').first()
    
    if not all([hr_sector, hr_dept, hr_position]):
        return
    
    # İnsan Kaynakları Temel Yetkinlik Testi
    hr_test = Test(
        title='İnsan Kaynakları Temel Yetkinlik Testi',
        description='İK alanında temel bilgi ve becerilerinizi ölçen kapsamlı test',
        sector_id=hr_sector.id,
        department_id=hr_dept.id,
        position_id=hr_position.id,
        difficulty_level=DifficultyLevel.INTERMEDIATE,
        duration_minutes=45,
        total_questions=15,
        passing_score=70,
        is_active=True,
        is_public=True,
        created_by=super_admin.id
    )
    db.session.add(hr_test)
    db.session.flush()
    
    # Test soruları
    hr_questions = [
        {
            'question_text': 'İşe alım sürecinde en önemli aşama hangisidir?',
            'question_type': TestType.MULTIPLE_CHOICE,
            'options': json.dumps({
                'A': 'CV inceleme',
                'B': 'Mülakat',
                'C': 'Referans kontrolü',
                'D': 'İş analizi'
            }),
            'correct_answer': 'D',
            'explanation': 'İş analizi, doğru kişiyi bulmak için pozisyonun gereksinimlerini belirler.',
            'points': 2
        },
        {
            'question_text': 'Performans değerlendirmesi ne sıklıkla yapılmalıdır?',
            'question_type': TestType.MULTIPLE_CHOICE,
            'options': json.dumps({
                'A': 'Ayda bir',
                'B': 'Üç ayda bir',
                'C': 'Altı ayda bir',
                'D': 'Yılda bir'
            }),
            'correct_answer': 'C',
            'explanation': 'Altı aylık periyotlar hem çalışan hem de yönetici için optimal süreyi sağlar.',
            'points': 1
        },
        {
            'question_text': 'İK\'nın temel fonksiyonları nelerdir?',
            'question_type': TestType.FILL_BLANK,
            'options': None,
            'correct_answer': 'İşe alım, eğitim, performans yönetimi, ücret yönetimi',
            'explanation': 'İK\'nın dört temel fonksiyonu bulunmaktadır.',
            'points': 3
        },
        {
            'question_text': 'Çalışan motivasyonu için maddi ödüller her zaman yeterlidir.',
            'question_type': TestType.YES_NO,
            'options': None,
            'correct_answer': 'Hayır',
            'explanation': 'Motivasyon sadece maddi değil, manevi faktörleri de içerir.',
            'points': 1
        },
        {
            'question_text': 'Şirketinizde yüksek performanslı bir çalışan sürekli işe geç geliyor ve bu durum diğer çalışanları rahatsız ediyor. Bu durumu nasıl çözersiniz?',
            'question_type': TestType.CASE_STUDY,
            'options': None,
            'correct_answer': 'Önce çalışanla birebir görüşme yaparak geç gelme nedenlerini anlarım. Kişisel sorunları varsa destek olurum, yoksa disiplin sürecini başlatırım.',
            'explanation': 'Vaka analizinde önce durumu anlamak, sonra çözüm üretmek önemlidir.',
            'points': 4
        }
    ]
    
    for i, q_data in enumerate(hr_questions):
        question = Question(
            test_id=hr_test.id,
            question_text=q_data['question_text'],
            question_type=q_data['question_type'],
            options=q_data['options'],
            correct_answer=q_data['correct_answer'],
            points=q_data['points'],
            explanation=q_data['explanation'],
            order_index=i + 1
        )
        db.session.add(question)
    
    # Liderlik Yetkinlik Testi
    leadership_test = Test(
        title='Liderlik Yetkinlikleri Değerlendirme Testi',
        description='Liderlik becerilerinizi ve yönetim yetkinliklerinizi ölçen test',
        sector_id=hr_sector.id,
        department_id=hr_dept.id,
        position_id=hr_position.id,
        difficulty_level=DifficultyLevel.ADVANCED,
        duration_minutes=60,
        total_questions=20,
        passing_score=75,
        is_active=True,
        is_public=True,
        created_by=super_admin.id
    )
    db.session.add(leadership_test)
    db.session.flush()
    
    # Liderlik test soruları
    leadership_questions = [
        {
            'question_text': 'Etkili liderliğin en önemli özelliği nedir?',
            'question_type': TestType.MULTIPLE_CHOICE,
            'options': json.dumps({
                'A': 'Otorite',
                'B': 'Karizma',
                'C': 'Empati',
                'D': 'Deneyim'
            }),
            'correct_answer': 'C',
            'explanation': 'Empati, takım üyelerini anlamak ve motive etmek için kritiktir.',
            'points': 2
        },
        {
            'question_text': 'Bir lider, ekibindeki çatışmaları nasıl yönetmelidir?',
            'question_type': TestType.CASE_STUDY,
            'options': None,
            'correct_answer': 'Tarafları dinler, ortak nokta arar, win-win çözüm üretir',
            'explanation': 'Çatışma yönetiminde objektif ve adil yaklaşım önemlidir.',
            'points': 4
        },
        {
            'question_text': 'Delegasyon yapmak liderlik zayıflığının göstergesidir.',
            'question_type': TestType.YES_NO,
            'options': None,
            'correct_answer': 'Hayır',
            'explanation': 'Delegasyon, ekip gelişimi ve verimlilik için önemli bir liderlik becerisidir.',
            'points': 1
        }
    ]
    
    for i, q_data in enumerate(leadership_questions):
        question = Question(
            test_id=leadership_test.id,
            question_text=q_data['question_text'],
            question_type=q_data['question_type'],
            options=q_data['options'],
            correct_answer=q_data['correct_answer'],
            points=q_data['points'],
            explanation=q_data['explanation'],
            order_index=i + 1
        )
        db.session.add(question)

if __name__ == '__main__':
    with app.app_context():
        init_database()
    
    app.run(debug=True, host='0.0.0.0', port=5000)