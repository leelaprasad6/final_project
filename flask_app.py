"""
COMPLETE Flask Backend - Phase 2 - ALL FIXES INTEGRATED
- Fixed topic names (no more "Topic 74")
- Added quiz history endpoint
- Added detailed analytics endpoint
- All mastery updates working
"""
import os, sys, json, uuid
from datetime import datetime
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import numpy as np

sys.path.append(os.path.dirname(__file__))
from database.models import *
from config.config import *
from utils.mastery import *
from utils.question_selector import *

app = Flask(__name__)
app.config['SECRET_KEY'] = 'change-in-production-secret-key'
CORS(app, supports_credentials=True, origins=["http://localhost:3000", "http://localhost:8501"])
ENGINE = get_engine()
init_database(ENGINE)

print("="*70)
print("  🚀 ADAPTIVE QUIZ BACKEND - PHASE 2 - ALL FIXES")
print("="*70)
print("  📊 Total Endpoints: 19 (17 + 2 new)")
print("  🔐 Auth: 4 | Assessment: 4 | Quiz: 4 | Analytics: 5 | Health: 1")
print("="*70)

# ============================================================================
# AUTHENTICATION ENDPOINTS (4)
# ============================================================================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register new user"""
    data = request.get_json() or {}
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    db = get_session(ENGINE)
    try:
        existing = db.query(User).filter_by(username=username).first()
        if existing:
            return jsonify({'error': 'Username already exists'}), 400
        
        user = User(
            username=username, 
            password_hash=generate_password_hash(password),
            is_new_user=True,
            assessment_completed=False
        )
        db.add(user)
        db.flush()
        
        metrics = UserMetrics(
            user_id=user.user_id, 
            overall_mastery=0.3,
            topic_mastery_vector=json.dumps([0.3]*200)
        )
        db.add(metrics)
        db.commit()
        
        session['user_id'] = user.user_id
        session['username'] = username
        
        return jsonify({
            'success': True, 
            'user': {'id': user.user_id, 'username': username},
            'needs_assessment': True
        })
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user"""
    data = request.get_json() or {}
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    db = get_session(ENGINE)
    try:
        user = db.query(User).filter_by(username=username).first()
        
        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        session['user_id'] = user.user_id
        session['username'] = username
        
        return jsonify({
            'success': True,
            'user': {'id': user.user_id, 'username': username},
            'needs_assessment': not user.assessment_completed
        })
    finally:
        db.close()


@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """Logout user"""
    session.clear()
    return jsonify({'success': True})


@app.route('/api/auth/status', methods=['GET'])
def auth_status():
    """Check authentication status"""
    user_id = session.get('user_id')
    username = session.get('username')
    
    if user_id and username:
        return jsonify({
            'authenticated': True,
            'user_id': user_id,
            'username': username
        })
    return jsonify({'authenticated': False})


# ============================================================================
# INITIAL ASSESSMENT ENDPOINTS (4) - 30 Questions
# ============================================================================

@app.route('/api/assessment/start', methods=['POST'])
def start_assessment():
    """Start 30-question initial assessment"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    db = get_session(ENGINE)
    try:
        questions = select_assessment_questions(db)
        
        if len(questions) < 30:
            return jsonify({'error': 'Could not generate assessment'}), 500
        
        quiz_session = QuizSession(
            session_id=str(uuid.uuid4()), 
            user_id=user_id, 
            session_type='assessment', 
            target_questions=30
        )
        db.add(quiz_session)
        db.commit()
        
        session['quiz_session_id'] = quiz_session.session_id
        session['assessment_questions'] = [q.question_id for q in questions]
        session['assessment_idx'] = 0
        
        return jsonify({
            'success': True, 
            'session_id': quiz_session.session_id,
            'total_questions': 30
        })
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@app.route('/api/assessment/next', methods=['POST'])
def assessment_next():
    """Get next assessment question"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    idx = session.get('assessment_idx', 0)
    q_ids = session.get('assessment_questions', [])
    
    if idx >= len(q_ids):
        return jsonify({'completed': True, 'message': 'Assessment complete'})
    
    db = get_session(ENGINE)
    try:
        q = db.query(Question).filter_by(question_id=q_ids[idx]).first()
        
        if not q:
            return jsonify({'error': 'Question not found'}), 404
        
        return jsonify({
            'success': True,
            'question': {
                'id': q.question_id, 
                'question_text': q.question_text, 
                'options': json.loads(q.options), 
                'subject': q.subject,
                'topic': q.topic,
                'difficulty': q.difficulty
            }, 
            'progress': {'current': idx+1, 'total': 30}
        })
    finally:
        db.close()


@app.route('/api/assessment/submit', methods=['POST'])
def assessment_submit():
    """Submit answer to assessment question"""
    user_id = session.get('user_id')
    session_id = session.get('quiz_session_id')
    
    if not user_id or not session_id:
        return jsonify({'error': 'No active session'}), 400
    
    data = request.get_json() or {}
    answer = data.get('answer')
    time_taken = data.get('time_taken', 60)
    
    idx = session.get('assessment_idx', 0)
    q_ids = session.get('assessment_questions', [])
    
    db = get_session(ENGINE)
    try:
        q = db.query(Question).filter_by(question_id=q_ids[idx]).first()
        
        is_correct = (int(answer) == q.correct_answer) if answer is not None else False
        
        response = QuestionResponse(
            session_id=session_id,
            user_id=user_id,
            question_id=q.question_id,
            topic_idx=q.topic_idx,
            subject=q.subject,
            difficulty=q.difficulty,
            user_answer=answer,
            is_correct=is_correct,
            time_taken=time_taken
        )
        db.add(response)
        
        quiz = db.query(QuizSession).filter_by(session_id=session_id).first()
        quiz.questions_answered += 1
        if is_correct:
            quiz.correct_answers += 1
        
        db.commit()
        
        session['assessment_idx'] = idx + 1
        
        return jsonify({
            'success': True, 
            'is_correct': is_correct,
            'correct_answer': q.correct_answer,
            'explanation': q.explanation,
            'completed': (idx + 1 >= 30)
        })
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@app.route('/api/assessment/complete', methods=['POST'])
def assessment_complete():
    """Complete assessment and calculate initial mastery"""
    user_id = session.get('user_id')
    session_id = session.get('quiz_session_id')
    
    if not user_id or not session_id:
        return jsonify({'error': 'No active session'}), 400
    
    db = get_session(ENGINE)
    try:
        responses = db.query(QuestionResponse).filter_by(session_id=session_id).all()
        
        by_subject = {}
        for r in responses:
            if r.subject not in by_subject:
                by_subject[r.subject] = []
            by_subject[r.subject].append({
                'is_correct': r.is_correct, 
                'difficulty': r.difficulty, 
                'topic_idx': r.topic_idx
            })
        
        overall, subjects = calculate_initial_mastery(by_subject)
        
        metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
        metrics.overall_mastery = overall
        
        for subj, mast in subjects.items():
            subject_record = UserSubjectMastery(
                user_id=user_id,
                subject=subj,
                mastery_level=mast
            )
            db.add(subject_record)
        
        # 🔴 FIX: Get actual topic names from questions
        topic_map = {}
        for r in responses:
            if r.topic_idx not in topic_map:
                q = db.query(Question).filter_by(question_id=r.question_id).first()
                topic_map[r.topic_idx] = q.topic  # ✅ Get actual topic name
        
        for r in responses:
            knowledge = db.query(UserKnowledge).filter_by(
                user_id=user_id, 
                topic_idx=r.topic_idx
            ).first()
            
            if not knowledge:
                knowledge = UserKnowledge(
                    user_id=user_id,
                    subject=r.subject,
                    topic=topic_map[r.topic_idx],  # ✅ Use actual topic name
                    topic_idx=r.topic_idx,
                    mastery_level=0.3,
                    attempts=1,
                    correct_answers=1 if r.is_correct else 0
                )
                db.add(knowledge)
        
        metrics.topic_mastery_vector = update_topic_mastery_vector(db, user_id)
        
        user = db.query(User).filter_by(user_id=user_id).first()
        user.assessment_completed = True
        user.is_new_user = False
        
        quiz = db.query(QuizSession).filter_by(session_id=session_id).first()
        quiz.is_completed = True
        quiz.completed_at = datetime.utcnow()
        
        db.commit()
        
        session.pop('quiz_session_id', None)
        session.pop('assessment_questions', None)
        session.pop('assessment_idx', None)
        
        return jsonify({
            'success': True,
            'overall_mastery': overall,
            'subject_masteries': subjects
        })
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


# ============================================================================
# ADAPTIVE QUIZ ENDPOINTS (4) - 25 Questions - RULE-BASED
# ============================================================================

@app.route('/api/quiz/start', methods=['POST'])
def start_quiz():
    """Start adaptive quiz for specific subject"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json() or {}
    subject = data.get('subject', 'General')
    
    db = get_session(ENGINE)
    try:
        quiz = QuizSession(
            session_id=str(uuid.uuid4()), 
            user_id=user_id, 
            session_type='adaptive', 
            subject=subject,
            target_questions=25
        )
        db.add(quiz)
        db.commit()
        
        session['quiz_session_id'] = quiz.session_id
        session['session_context'] = {
            'questions_answered': 0,
            'correct_answers': 0,
            'current_difficulty': 0.5,
            'topics': [],
            'asked_question_ids': []
        }
        
        return jsonify({
            'success': True, 
            'session_id': quiz.session_id
        })
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@app.route('/api/quiz/next', methods=['POST'])
def quiz_next():
    """Get next adaptive question (RULE-BASED)"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    ctx = session.get('session_context', {})
    
    if ctx.get('questions_answered', 0) >= 25:
        return jsonify({'completed': True, 'message': 'Quiz complete'})
    
    db = get_session(ENGINE)
    try:
        q = select_next_question_adaptive(db, user_id, ctx)
        
        if not q:
            return jsonify({'error': 'No questions available'}), 404
        
        ctx['asked_question_ids'].append(q.question_id)
        ctx['topics'].append({'topic_idx': q.topic_idx, 'topic': q.topic})
        session['session_context'] = ctx
        session['current_question_id'] = q.question_id
        
        return jsonify({
            'success': True,
            'question': {
                'id': q.question_id, 
                'question_text': q.question_text,
                'options': json.loads(q.options), 
                'topic': q.topic,
                'subject': q.subject,
                'difficulty': q.difficulty,
                'difficulty_level': q.difficulty_level
            },
            'progress': {
                'current': ctx['questions_answered'] + 1, 
                'total': 25
            }
        })
    finally:
        db.close()


@app.route('/api/quiz/submit', methods=['POST'])
def quiz_submit():
    """Submit answer to adaptive quiz question"""
    user_id = session.get('user_id')
    question_id = session.get('current_question_id')
    
    if not user_id or not question_id:
        return jsonify({'error': 'No active question'}), 400
    
    data = request.get_json() or {}
    answer = data.get('answer')
    time_taken = data.get('time_taken', 60)
    
    db = get_session(ENGINE)
    try:
        q = db.query(Question).filter_by(question_id=question_id).first()
        
        is_correct = (int(answer) == q.correct_answer) if answer is not None else False
        
        db.add(QuestionResponse(
            session_id=session['quiz_session_id'],
            user_id=user_id,
            question_id=q.question_id,
            topic_idx=q.topic_idx,
            subject=q.subject,
            difficulty=q.difficulty,
            user_answer=answer,
            is_correct=is_correct,
            time_taken=time_taken
        ))
        
        quiz = db.query(QuizSession).filter_by(session_id=session['quiz_session_id']).first()
        quiz.questions_answered += 1
        if is_correct:
            quiz.correct_answers += 1
        
        ctx = session.get('session_context', {})
        ctx['questions_answered'] = quiz.questions_answered
        ctx['correct_answers'] = quiz.correct_answers
        session['session_context'] = ctx
        
        knowledge = db.query(UserKnowledge).filter_by(
            user_id=user_id, 
            topic_idx=q.topic_idx
        ).first()
        
        if not knowledge:
            knowledge = UserKnowledge(
                user_id=user_id,
                subject=q.subject,
                topic=q.topic,
                topic_idx=q.topic_idx,
                mastery_level=0.3
            )
            db.add(knowledge)
            db.flush()
        
        new_mastery, confidence = calculate_topic_mastery(knowledge, [{
            'is_correct': is_correct, 
            'difficulty': q.difficulty
        }])
        
        knowledge.mastery_level = new_mastery
        knowledge.confidence = confidence
        knowledge.attempts += 1
        if is_correct:
            knowledge.correct_answers += 1
        knowledge.last_reviewed_at = datetime.utcnow()
        knowledge.review_count = (knowledge.review_count or 0) + 1
        
        # Update subject mastery
        subject_topics = db.query(UserKnowledge).filter_by(
            user_id=user_id,
            subject=q.subject
        ).all()
        
        if subject_topics:
            avg_subject_mastery = np.mean([t.mastery_level for t in subject_topics])
            
            subject_record = db.query(UserSubjectMastery).filter_by(
                user_id=user_id,
                subject=q.subject
            ).first()
            
            if subject_record:
                subject_record.mastery_level = avg_subject_mastery
        
        # Update UserMetrics counters
        metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
        metrics.total_questions_answered += 1
        if is_correct:
            metrics.total_correct_answers += 1
        
        metrics.avg_accuracy = (
            metrics.total_correct_answers / metrics.total_questions_answered
            if metrics.total_questions_answered > 0 else 0.0
        )
        
        # Adaptive difficulty adjustment
        accuracy = ctx['correct_answers'] / max(1, ctx['questions_answered'])
        
        if accuracy > 0.7:
            ctx['current_difficulty'] = min(1.0, ctx['current_difficulty'] + 0.05)
        elif accuracy < 0.4:
            ctx['current_difficulty'] = max(0.2, ctx['current_difficulty'] - 0.05)
        
        session['session_context'] = ctx
        
        db.commit()
        
        return jsonify({
            'success': True, 
            'is_correct': is_correct,
            'correct_answer': q.correct_answer,
            'explanation': q.explanation
        })
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@app.route('/api/quiz/end', methods=['POST'])
def end_quiz():
    """End adaptive quiz and generate recommendations"""
    user_id = session.get('user_id')
    session_id = session.get('quiz_session_id')
    
    if not user_id or not session_id:
        return jsonify({'error': 'No active session'}), 400
    
    db = get_session(ENGINE)
    try:
        quiz = db.query(QuizSession).filter_by(session_id=session_id).first()
        quiz.is_completed = True
        quiz.completed_at = datetime.utcnow()
        
        subjects = db.query(UserSubjectMastery).filter_by(user_id=user_id).all()
        if subjects:
            overall = np.mean([s.mastery_level for s in subjects])
            metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
            metrics.overall_mastery = overall
            metrics.topic_mastery_vector = update_topic_mastery_vector(db, user_id)
        
        weak = db.query(UserKnowledge).filter(
            UserKnowledge.user_id == user_id,
            UserKnowledge.mastery_level < 0.4
        ).order_by(UserKnowledge.mastery_level).limit(5).all()
        
        db.commit()
        
        session.pop('quiz_session_id', None)
        session.pop('session_context', None)
        session.pop('current_question_id', None)
        
        accuracy_pct = (
            f"{(quiz.correct_answers/quiz.questions_answered*100):.1f}%" 
            if quiz.questions_answered > 0 else "0%"
        )
        
        return jsonify({
            'success': True,
            'summary': {
                'questions_answered': quiz.questions_answered,
                'correct_answers': quiz.correct_answers,
                'accuracy': accuracy_pct
            },
            'weak_topics': [{
                'topic': t.topic,
                'topic_idx': t.topic_idx,
                'subject': t.subject,
                'mastery_level': t.mastery_level
            } for t in weak],
            'redirect_to_recommendations': True
        })
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


# ============================================================================
# ANALYTICS & RECOMMENDATIONS ENDPOINTS (5)
# ============================================================================

@app.route('/api/analytics/overview', methods=['GET'])
def analytics_overview():
    """Get user analytics overview"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    db = get_session(ENGINE)
    try:
        metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
        
        completed = db.query(UserKnowledge).filter(
            UserKnowledge.user_id == user_id,
            UserKnowledge.mastery_level > 0.9,
            UserKnowledge.attempts > 15
        ).count()
        
        weak = db.query(UserKnowledge).filter(
            UserKnowledge.user_id == user_id,
            UserKnowledge.mastery_level < 0.4
        ).order_by(UserKnowledge.mastery_level).limit(3).all()
        
        return jsonify({
            'success': True,
            'overall_mastery': metrics.overall_mastery if metrics else 0.3,
            'total_questions': metrics.total_questions_answered if metrics else 0,
            'avg_accuracy': metrics.avg_accuracy if metrics else 0.0,
            'completed_topics': completed,
            'total_topics': 200,
            'weak_topics': [{
                'topic': t.topic, 
                'mastery': t.mastery_level
            } for t in weak]
        })
    finally:
        db.close()


@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    """Get personalized recommendations"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    db = get_session(ENGINE)
    try:
        weak_topics = db.query(UserKnowledge).filter(
            UserKnowledge.user_id == user_id,
            UserKnowledge.mastery_level < 0.4
        ).order_by(UserKnowledge.mastery_level).limit(5).all()
        
        recommendations = []
        for topic in weak_topics:
            content = db.query(ContentLibrary).filter_by(
                topic_idx=topic.topic_idx
            ).limit(3).all()
            
            recommendations.append({
                'topic': topic.topic,
                'topic_idx': topic.topic_idx,
                'subject': topic.subject,
                'mastery_level': topic.mastery_level,
                'content': [{
                    'title': c.title,
                    'type': c.content_type,
                    'url': c.url,
                    'duration': c.duration_minutes,
                    'rating': c.rating
                } for c in content]
            })
        
        return jsonify({
            'success': True,
            'weak_topics': recommendations
        })
    finally:
        db.close()


# 🆕 NEW: Quiz History Endpoint
@app.route('/api/quiz/history', methods=['GET'])
def quiz_history():
    """Get user's quiz history"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    db = get_session(ENGINE)
    try:
        sessions = db.query(QuizSession).filter(
            QuizSession.user_id == user_id,
            QuizSession.is_completed == True
        ).order_by(QuizSession.completed_at.desc()).limit(20).all()
        
        history = [{
            'session_id': s.session_id,
            'subject': s.subject,
            'session_type': s.session_type,
            'questions_answered': s.questions_answered,
            'correct_answers': s.correct_answers,
            'completed_at': s.completed_at.isoformat() if s.completed_at else None
        } for s in sessions]
        
        return jsonify({'success': True, 'sessions': history})
    finally:
        db.close()


# 🆕 NEW: Detailed Analytics Endpoint
@app.route('/api/analytics/detailed', methods=['GET'])
def analytics_detailed():
    """Get comprehensive analytics data"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    db = get_session(ENGINE)
    try:
        metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
        
        subjects = db.query(UserSubjectMastery).filter_by(user_id=user_id).all()
        subject_masteries = [{
            'subject': s.subject,
            'mastery': s.mastery_level
        } for s in subjects]
        
        completed = db.query(UserKnowledge).filter(
            UserKnowledge.user_id == user_id,
            UserKnowledge.mastery_level > 0.9,
            UserKnowledge.attempts > 15
        ).count()
        
        sessions = db.query(QuizSession).filter(
            QuizSession.user_id == user_id,
            QuizSession.is_completed == True
        ).order_by(QuizSession.completed_at.desc()).limit(20).all()
        
        quiz_history = [{
            'session_id': s.session_id,
            'subject': s.subject,
            'questions_answered': s.questions_answered,
            'correct_answers': s.correct_answers,
            'completed_at': s.completed_at.isoformat() if s.completed_at else None
        } for s in sessions]
        
        progress_data = []
        for s in sessions[:10]:
            if s.questions_answered > 0:
                progress_data.append({
                    'date': s.completed_at.isoformat() if s.completed_at else None,
                    'accuracy': s.correct_answers / s.questions_answered
                })
        
        responses = db.query(QuestionResponse).filter_by(user_id=user_id).all()
        difficulty_stats = {
            'level_1': {'correct': 0, 'total': 0},
            'level_2': {'correct': 0, 'total': 0},
            'level_3': {'correct': 0, 'total': 0},
            'level_4': {'correct': 0, 'total': 0},
            'level_5': {'correct': 0, 'total': 0},
        }
        
        for r in responses:
            level_key = f'level_{int(r.difficulty * 5) + 1}'
            if level_key in difficulty_stats:
                difficulty_stats[level_key]['total'] += 1
                if r.is_correct:
                    difficulty_stats[level_key]['correct'] += 1
        
        return jsonify({
            'success': True,
            'overall_mastery': metrics.overall_mastery if metrics else 0.3,
            'total_questions': metrics.total_questions_answered if metrics else 0,
            'avg_accuracy': metrics.avg_accuracy if metrics else 0.0,
            'completed_topics': completed,
            'subject_masteries': subject_masteries,
            'quiz_history': quiz_history,
            'progress_over_time': progress_data,
            'difficulty_stats': difficulty_stats
        })
    finally:
        db.close()


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    db = get_session(ENGINE)
    try:
        count = db.query(Question).count()
        return jsonify({
            'status': 'healthy', 
            'questions': count,
            'database': 'connected'
        })
    finally:
        db.close()


# ============================================================================
# RUN SERVER
# ============================================================================

if __name__ == '__main__':
    print("\n✅ All endpoints loaded successfully!")
    print("🌐 Server: http://localhost:5000")
    print("🧪 Health: http://localhost:5000/api/health\n")
    app.run(debug=True, host='0.0.0.0', port=5000)