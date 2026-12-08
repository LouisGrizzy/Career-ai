from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models import db, User
from . import auth_bp  # <--- (ဒီစာကြောင်းလေး အမှန်ဖြစ်သွားပါပြီ)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('main.index'))
        else:
            lang = current_user.preferred_language if current_user.is_authenticated else 'en'
            msg = "Invalid email or password." if lang == 'en' else "အီးမေးလ် သို့မဟုတ် စကားဝှက် မှားယွင်းနေပါသည်။ (Invalid)"
            flash(msg, 'danger')
            
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        lang = 'en'
        
        if len(password) < 7:
            msg = "Password must be at least 7 characters long." if lang == 'en' else "စကားဝှက်သည် အနည်းဆုံး စာလုံးရေ ၇ လုံး ရှိရပါမည်။"
            flash(msg, 'danger')
            return redirect(url_for('auth.register'))
            
        if password != confirm_password:
            msg = "Passwords do not match." if lang == 'en' else "စကားဝှက်များ တူညီမှုမရှိပါ။"
            flash(msg, 'danger')
            return redirect(url_for('auth.register'))
            
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            msg = "Email already registered." if lang == 'en' else "ဤအီးမေးလ်ဖြင့် အကောင့်ဖွင့်ပြီးဖြစ်ပါသည်။"
            flash(msg, 'danger')
            return redirect(url_for('auth.register'))
            
        new_user = User(name=name, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        login_user(new_user)
        return redirect(url_for('main.index'))
        
    return render_template('auth/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))