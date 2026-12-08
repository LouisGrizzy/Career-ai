import re
import json
import os
from flask import request, jsonify, session, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from groq import Groq
from datetime import timedelta
from . import assessment_bp
from app import db
from app.models import UserProfile, AssessmentHistory

# Groq Client ကို Initialize လုပ်ခြင်း
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

def get_real_target_field(user):
    """
    Database ထဲမှ UserProfile ၏ target_field ကို အတိအကျ ဆွဲထုတ်မည်။
    """
    profile = UserProfile.query.filter_by(user_id=user.id).first()
    if profile and profile.target_field:
        return str(profile.target_field).strip()
        
    return getattr(user, 'job_title', 'General Professional')


@assessment_bp.route('/take', methods=['GET', 'POST'])
@login_required
def take_assessment():
    if request.method == 'POST':
        assessment_answers = ""
        
        if request.is_json:
            req_data = request.get_json()
            answers_dict = req_data.get('answers', {})
            idx = 1
            for key, val in answers_dict.items():
                assessment_answers += f"Question {idx}: {key}\nAnswer {idx}: {val}\n\n"
                idx += 1
        else:
            for i in range(10):
                question_key = f"question_{i}"
                selection_key = f"selection_{i}"
                custom_key = f"custom_{i}"
                
                if question_key in request.form:
                    q_text = request.form.get(question_key)
                    selection = request.form.get(selection_key, "")
                    if selection == 'other':
                        a_text = request.form.get(custom_key, "No answer provided")
                    else:
                        a_text = selection if selection else "No answer provided"
                    assessment_answers += f"Question {i+1}: {q_text}\nAnswer {i+1}: {a_text}\n\n"
                
        if not assessment_answers:
            assessment_answers = "User did not provide any specific answers."

        # User Profile Data အပြည့်အစုံကို ဆွဲထုတ်ခြင်း
        user_target = get_real_target_field(current_user)
        user_major = getattr(current_user, 'major', 'General')
        profile = UserProfile.query.filter_by(user_id=current_user.id).first()
        
        user_skills = getattr(profile, 'skills', 'Not specified') if profile else 'Not specified'
        user_interests = getattr(profile, 'interests', 'Not specified') if profile else 'Not specified'
        user_salary = getattr(profile, 'expected_salary', 'Not specified') if profile else 'Not specified'
        user_experience = getattr(profile, 'work_experience', 'Not specified') if profile else 'Not specified'
        
        user_data = f"""
        Name: {getattr(current_user, 'name', getattr(current_user, 'username', current_user.email))}
        Target Field / Career: {user_target}
        Major / Background: {user_major}
        Skills: {user_skills}
        Interests: {user_interests}
        Experience: {user_experience}
        Expected Salary: {user_salary}
        """
        
        current_lang = session.get('lang', 'en')
        target_language = "Burmese (Myanmar language)" if current_lang == 'my' else "English"

        if current_lang == 'my':
            headings = """
            <h3 style="color: #0d6efd; border-bottom: 2px solid #0d6efd; padding-bottom: 8px; margin-bottom: 15px;">🌟 ၁။ အကြံပြုထားသော အလုပ်အကိုင် (၅) ခု နှင့် ဈေးကွက်/လစာ ခန့်မှန်းချက်များ</h3>
            <h3>၂။ လျှောက်ထားရန် သင့်တော်သော ကုမ္ပဏီအမျိုးအစားများ</h3>
            <h3>၃။ အသုံးချသင့်သော အဓိက အားသာချက်များ</h3>
            """
        else:
            headings = """
            <h3 style="color: #0d6efd; border-bottom: 2px solid #0d6efd; padding-bottom: 8px; margin-bottom: 15px;">🌟 1. Top 5 Recommended Careers & Market Insights</h3>
            <h3>2. Target Company Types & Industries</h3>
            <h3>3. Key Strengths to Leverage</h3>
            """

        prompt = f"""
        You are an expert AI Career Counselor for the '{user_target}' industry. Analyze the following user profile and assessment answers thoroughly to provide a highly personalized career recommendation report.
        
        CRITICAL RULES: 
        1. FIELD RELEVANCE: The user's specific target career field is '{user_target}'. ALL career recommendations and insights MUST STRICTLY relate to '{user_target}'. Do NOT suggest unrelated fields.
        2. OUTPUT FORMAT: The output must be pure HTML. You must ONLY use <p>, <ul>, <li>, <strong>, and <span> tags. Absolutely NO markdown code blocks.
        3. LANGUAGE: Generate the detailed explanations strictly in {target_language}.
        4. EXACT HEADINGS: You MUST use the exact headings provided below. Do not change or translate them yourself. Just fill in the explanations below each heading.
        5. SPECIFIC CONTENT INSTRUCTIONS:
            - COMPLETELY REMOVE "Career Match Overview", "Action Plan", and "Positioning Strategy". Do not write about them.
            - Under the FIRST heading (Top 5 Recommended Careers & Market Insights), provide exactly 5 recommended roles highly relevant to '{user_target}'.
            - STYLE & CONTENT REQUIREMENT: For each role, you MUST include the Role Name (highlighted), Core Responsibilities, and the Typical Salary Range.
            - Format EXACTLY like this: <li><strong style="color: #ffc107;">Role Name</strong> - Core Responsibilities... - <strong>Salary/Market Insight:</strong> [Insert Expected Salary Range]</li>
        6. BEHAVIORAL ANALYSIS (CRITICAL): Evaluate the user's answers based on their soft skills, problem-solving style, and cultural fit. Do not grade them like a technical exam. Recommend roles that fit their work style and personality.

        --- USER PROFILE ---
        {user_data}
        
        --- ASSESSMENT ANSWERS ---
        {assessment_answers}
        
        --- REQUIRED HTML STRUCTURE ---
        {headings}
        (Fill in your professional analysis under each heading using <p> and <ul> tags in {target_language}.)
        """

        try:
            completion = client.chat.completions.create(
                model="openai/gpt-oss-120b", 
                messages=[
                    {"role": "system", "content": "You are a professional career counselor assistant. Never output markdown code blocks. Always tailor recommendations strictly to the user's stated target field."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.6,
                max_tokens=4000,
            )
            
            if not completion.choices or not completion.choices[0].message.content:
                raise ValueError("AI returned an empty response.")

            ai_result = completion.choices[0].message.content
            ai_result = ai_result.replace("```html", "").replace("```", "").strip()
            
            try:
                new_history = AssessmentHistory(
                    user_id=current_user.id,
                    target_field=user_target,
                    ai_result=ai_result
                )
                db.session.add(new_history)
                db.session.commit()
            except Exception as db_err:
                print("Error saving history:", str(db_err))
                db.session.rollback()
            
            session['ai_result'] = ai_result
            
            if request.is_json:
                return jsonify({"status": "success", "redirect_url": url_for('assessment.result')})
            
            return redirect(url_for('assessment.result'))
        
        except Exception as e:
            print("Final Report Error: ", e)
            if request.is_json:
                return jsonify({"status": "error", "message": str(e)}), 200
            return f"An error occurred while generating the report: {str(e)}", 500

    return render_template('assessment/index.html')


@assessment_bp.route('/result')
@login_required
def result():
    ai_result = session.get('ai_result', '<p>No assessment result found. Please take the assessment first.</p>')
    return render_template('assessment/result.html', ai_result=ai_result)


@assessment_bp.route('/generate_questions', methods=['POST'])
@login_required
def generate_dynamic_questions():
    data = request.get_json() if request.is_json else {}
    
    # User Profile Data အပြည့်အစုံကို ဆွဲထုတ်ခြင်း
    target_field = get_real_target_field(current_user)
    user_major = getattr(current_user, 'major', 'General')
    profile = UserProfile.query.filter_by(user_id=current_user.id).first()
    
    user_skills = getattr(profile, 'skills', 'Not specified') if profile else 'Not specified'
    user_interests = getattr(profile, 'interests', 'Not specified') if profile else 'Not specified'
    user_experience = getattr(profile, 'work_experience', 'Not specified') if profile else 'Not specified'
    
    current_lang = session.get('lang', 'en')
    target_language = "Burmese (Myanmar language)" if current_lang == 'my' else "English"

    prompt = f"""
    Role: Expert Assessor in the field of '{target_field}'.
    Task: Generate EXACTLY 10 situational assessment questions specifically for a professional targeting the '{target_field}' sector.
    
    --- USER PROFILE DATA ---
    Target Field: {target_field}
    Major/Background: {user_major}
    Skills: {user_skills}
    Interests: {user_interests}
    Experience Level: {user_experience}
    
    CRITICAL RULES TO AVOID REPETITION & QUIZ FORMAT (MUST FOLLOW):
    1. FOCUS ON BEHAVIOR, NOT TECHNICAL EXAMS: Do NOT generate technical trivia, coding quizzes, or tool-specific exam questions (e.g., do not ask how to write SQL queries or code). The questions MUST focus ONLY on workplace behaviors, soft skills, problem-solving preferences, teamwork, and situational judgment.
    2. Every single question MUST cover a completely DIFFERENT real-world workplace scenario relevant to the User's Skills and Interests.
    3. DO NOT repeat the same words, phrasing, or situations across questions.
    4. The 3 options for each question MUST be distinctly different behavioral choices and make logical sense.
    5. If responding in Myanmar (Burmese) language, use natural, professional phrasing. ABSOLUTELY DO NOT loop or repeat words (e.g., do not repeat phrases like "မိမိအကယ်ဒမီအတွင်း"). Ensure high linguistic diversity.
    6. STRICT RELEVANCE: All 10 questions MUST be highly relevant to the workplace culture of '{target_field}'. 
    7. OUTPUT FORMAT: Return ONLY a valid JSON object. No markdown tags like ```json.
    8. LANGUAGE: Write ALL questions and ALL 3 options entirely in {target_language}.
    9. OPTIONS: Provide exactly 3 distinct choices per question. Do NOT include an 'Other' option.
    
    Format example:
    {{
        "questions": [
            {{
                "question": "Scenario question strictly related to {target_field} in {target_language}?",
                "options": ["Choice 1", "Choice 2", "Choice 3"]
            }}
        ]
    }}
    """

    ai_result = ""
    try:
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b", 
            messages=[
                {"role": "system", "content": f"You are a precise JSON generator. Output only raw JSON format without markdown. Generate exactly 10 questions focused purely on {target_field}. NEVER repeat words endlessly in a loop."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            frequency_penalty=0.6,
            presence_penalty=0.6,
            max_tokens=4000,
        )
        
        if not completion.choices or not completion.choices[0].message.content:
            raise ValueError("AI returned an empty response.")

        ai_result = completion.choices[0].message.content.strip()
        
        if "```json" in ai_result:
            ai_result = ai_result.split("```json")[1].split("```")[0].strip()
        elif "```" in ai_result:
            ai_result = ai_result.split("```")[1].split("```")[0].strip()
            
        parsed_data = None
        try:
            parsed_data = json.loads(ai_result, strict=False)
        except json.JSONDecodeError:
            match = re.search(r'\{[\s\S]*\}', ai_result)
            if match:
                try:
                    parsed_data = json.loads(match.group(0), strict=False)
                except:
                    pass

        if not parsed_data or not isinstance(parsed_data, dict) or "questions" not in parsed_data:
            raise ValueError("Failed to parse valid JSON containing 'questions' array from AI response.")

        questions = parsed_data["questions"]
        return jsonify({"status": "success", "questions": questions})
        
    except Exception as e:
        print("====== AI JSON ERROR ======")
        print(f"Target Field Sent: {target_field}")
        print("Error Details:", str(e))
        try:
            print("Raw AI Output:", ai_result)
        except:
            pass
        print("===========================")
        return jsonify({
            "status": "error", 
            "message": f"AI မှ '{target_field}' နှင့်ပတ်သက်သော မေးခွန်းထုတ်ပေးမှု အဆင်မပြေပါ။ ကျေးဇူးပြု၍ ပြန်လည်စမ်းသပ်ကြည့်ပါ။"
        }), 200


@assessment_bp.route('/history/<int:history_id>')
@login_required
def view_history_detail(history_id):
    history_item = AssessmentHistory.query.get_or_404(history_id)
    
    if history_item.user_id != current_user.id:
        return "Unauthorized Access", 403
        
    session['ai_result'] = history_item.ai_result
    return redirect(url_for('assessment.result'))


# ==========================================
# MOCK INTERVIEW FLASHCARDS ROUTES
# ==========================================

@assessment_bp.route('/interview/start')
@login_required
def start_interview():
    current_lang = session.get('lang', 'en')
    return render_template('assessment/interview.html', current_lang=current_lang)

@assessment_bp.route('/interview/generate', methods=['POST'])
@login_required
def generate_interview_questions():
    target_field = get_real_target_field(current_user)
    
    # တွေ့ဆုံမေးမြန်းမှုအတွက်ပါ Profile အချက်အလက်များကို ထည့်သွင်းပေးခြင်း
    profile = UserProfile.query.filter_by(user_id=current_user.id).first()
    user_skills = getattr(profile, 'skills', 'Not specified') if profile else 'Not specified'

    current_lang = session.get('lang', 'en')
    target_language = "Burmese (Myanmar language)" if current_lang == 'my' else "English"

    prompt = f"""
    You are an expert career counselor. 
    Generate exactly 6 realistic interview questions for a professional targeting the '{target_field}' role.
    Consider their skills: {user_skills}.
    
    RULES:
    1. Output ONLY a valid JSON object. No default text.
    2. The JSON MUST contain a single key "questions" containing an array of exactly 6 objects.
    3. LANGUAGE: Write ALL text entirely in {target_language}.
    4. NO QUOTES: DO NOT use single quotes (') or double quotes (") anywhere inside the text values. None at all.
    5. TONE & STYLE (CRITICAL): Write the suggestive_answers as friendly, encouraging, and supportive career coaching advice.
    
    Exact JSON Structure Required:
    {{
        "questions": [
            {{
                "question": "Question specifically related to {target_field}?",
                "suggestive_answers": [
                    "Friendly coaching tip 1.",
                    "Friendly coaching tip 2.",
                    "Friendly coaching tip 3."
                ]
            }}
        ]
    }}
    """

    ai_result = ""
    try:
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b", 
            messages=[
                {"role": "system", "content": "You are a pure JSON API. Output only valid JSON. Do not use any quotation marks inside the text strings."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4000,
        )
        
        if not completion.choices or not completion.choices[0].message.content:
            raise ValueError("AI returned an empty response.")

        ai_result = completion.choices[0].message.content.strip()
        
        cleaned_result = re.sub(r'^```[a-zA-Z]*\n', '', ai_result)
        cleaned_result = re.sub(r'```$', '', cleaned_result).strip()
            
        parsed_data = None
        try:
            parsed_data = json.loads(cleaned_result, strict=False)
        except json.JSONDecodeError:
            match = re.search(r'\{[\s\S]*\}', cleaned_result)
            if match:
                potential_json = match.group(0)
                potential_json = potential_json.replace('\n', ' ').replace('\r', '').replace('\t', ' ')
                try:
                    parsed_data = json.loads(potential_json, strict=False)
                except json.JSONDecodeError:
                    pass
        
        if not parsed_data or not isinstance(parsed_data, dict) or "questions" not in parsed_data:
            raise ValueError("Failed to parse valid JSON containing 'questions' array from AI response.")

        return jsonify({"status": "success", "questions": parsed_data["questions"]})
        
    except Exception as e:
        print("====== INTERVIEW AI JSON ERROR ======")
        print("Error Details:", str(e))
        return jsonify({
            "status": "error", 
            "message": "AI မှ မေးခွန်းထုတ်ပေးမှု အဆင်မပြေပါ။ ကျေးဇူးပြု၍ ပြန်လည်စမ်းသပ်ပါ။"
        }), 200


# ==========================================
# DELETE HISTORY ROUTES
# ==========================================

@assessment_bp.route('/history/delete/<int:history_id>', methods=['POST'])
@login_required
def delete_assessment_history(history_id):
    history_item = AssessmentHistory.query.get_or_404(history_id)
    
    if history_item.user_id != current_user.id:
        return "Unauthorized Access", 403
        
    db.session.delete(history_item)
    db.session.commit()
    return redirect(url_for('main.history'))