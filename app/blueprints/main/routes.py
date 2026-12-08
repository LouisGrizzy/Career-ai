from flask import render_template, session, redirect, request
from flask_login import current_user, login_required  # <--- ဒီနေရာမှာ login_required ကို ထည့်ပေးပါ
from app.blueprints.main import main_bp
from app import db
from datetime import timedelta

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/set_language/<lang>')
def set_language(lang):
    if lang in ['en', 'my']:
        session['lang'] = lang
        if current_user.is_authenticated:
            current_user.preferred_language = lang
            db.session.commit()
            
    return redirect(request.referrer or '/')

from app.models import AssessmentHistory

@main_bp.route('/history')
@login_required
def history():
    current_lang = session.get('lang', 'en')
    user_histories = AssessmentHistory.query.filter_by(user_id=current_user.id).order_by(AssessmentHistory.created_at.desc()).all()
    
    # မြန်မာစံတော်ချိန် (UTC + 6:30) သို့ ပြောင်းလဲခြင်း
    for item in user_histories:
        item.local_time = item.created_at + timedelta(hours=6, minutes=30)
        
    return render_template('main/history.html', current_lang=current_lang, histories=user_histories)