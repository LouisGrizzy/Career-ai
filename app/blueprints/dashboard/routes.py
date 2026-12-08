from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import db, UserProfile
from datetime import datetime
from . import dashboard_bp

@dashboard_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    profile = UserProfile.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'POST':
        if not profile:
            profile = UserProfile(user_id=current_user.id)
            db.session.add(profile)
            
        profile.dob = request.form.get('dob')
        if profile.dob:
            try:
                dob_date = datetime.strptime(profile.dob, '%Y-%m-%d')
                today = datetime.today()
                profile.age = today.year - dob_date.year - ((today.month, today.day) < (dob_date.month, dob_date.day))
            except ValueError:
                profile.age = None
        
        profile.region = request.form.get('region')
        profile.city = request.form.get('city')
        
        profile.education_level = request.form.get('education_level')
        profile.major = request.form.get('major')
        profile.university = request.form.get('university')
        
        # --- ပြင်ဆင်ထားသော အပိုင်း (Target Field) ---
        target = request.form.get('target_field')
        # HTML မှ Dropdown value သည် 'Other (Custom)' ဖြစ်နေပါက ဖမ်းမိစေရန် သေချာစစ်ဆေးခြင်း
        if target and target.strip().lower() in ['other', 'other (custom)', 'other(custom)']:
            custom_target = request.form.get('target_field_other')
            profile.target_field = custom_target.strip() if custom_target else "General Professional"
        else:
            profile.target_field = target
        # ----------------------------------------
            
        profile.salary_currency = request.form.get('salary_currency')
        
        expected_salary_raw = request.form.get('expected_salary')
        if expected_salary_raw and expected_salary_raw.isdigit():
            profile.expected_salary = int(expected_salary_raw)
        else:
            profile.expected_salary = None
            
        profile.salary_duration = request.form.get('salary_duration')
        
        has_exp = request.form.get('has_exp') == 'yes'
        profile.has_work_experience = has_exp
        
        if has_exp:
            exp_titles = request.form.getlist('exp_title[]')
            exp_companies = request.form.getlist('exp_company[]')
            exp_durations = request.form.getlist('exp_duration[]')
            experiences = []
            for i in range(len(exp_titles)):
                if exp_titles[i].strip():
                    experiences.append({
                        'title': exp_titles[i].strip(),
                        'company': exp_companies[i].strip(),
                        'duration': exp_durations[i].strip()
                    })
            profile.work_experience = experiences
        else:
            profile.work_experience = [] 
            
        profile.skills = [s.strip() for s in request.form.get('skills_hidden', '').split(',') if s.strip()]
        profile.interests = [i.strip() for i in request.form.get('interests_hidden', '').split(',') if i.strip()]
        profile.work_preferences = [p.strip() for p in request.form.get('work_preferences_hidden', '').split(',') if p.strip()]
        
        db.session.commit()
        
        lang = getattr(current_user, 'preferred_language', 'en')
        success_msg = "Profile saved successfully!" if lang == 'en' else "ကိုယ်ရေးအချက်အလက် အောင်မြင်စွာ သိမ်းဆည်းပြီးပါပြီ!"
        flash(success_msg, 'success')
        
        return redirect(url_for('dashboard.profile'))
        
    return render_template('dashboard/profile.html', profile=profile)