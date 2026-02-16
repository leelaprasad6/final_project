"""
Rule-based adaptive question selector
(Will be replaced by PPO later)
"""
import random
import json
from collections import Counter

def select_assessment_questions(db):
    """
    Select 30 questions for initial assessment
    3 per subject: 1 from level 1, 3, 5
    """
    from database.models import Question
    from config.config import SUBJECTS
    
    questions = []
    
    for subject in SUBJECTS.keys():
        # Level 1 (0.2-0.35)
        q1 = db.query(Question).filter(
            Question.subject == subject,
            Question.difficulty.between(0.2, 0.35)
        ).order_by(func.random()).first()
        
        # Level 3 (0.5-0.65)
        q3 = db.query(Question).filter(
            Question.subject == subject,
            Question.difficulty.between(0.5, 0.65)
        ).order_by(func.random()).first()
        
        # Level 5 (0.85-1.0)
        q5 = db.query(Question).filter(
            Question.subject == subject,
            Question.difficulty.between(0.85, 1.0)
        ).order_by(func.random()).first()
        
        if q1 and q3 and q5:
            questions.extend([q1, q3, q5])
    
    random.shuffle(questions)
    return questions

def select_next_question_adaptive(db, user_id, session_context):
    """
    RULE-BASED adaptive selection
    
    Logic:
    - If accuracy > 0.7: increase difficulty
    - If accuracy < 0.4: decrease difficulty
    - Topic: weighted by (1 - mastery)
    - Constraints: no duplicates, 40% diversity, max 3 per topic
    """
    from database.models import Question, UserKnowledge
    
    asked_ids = session_context.get('asked_question_ids', [])
    session_topics = session_context.get('topics', [])
    topic_counts = Counter([t['topic_idx'] for t in session_topics])
    
    # Calculate current difficulty
    questions_answered = session_context.get('questions_answered', 0)
    correct = session_context.get('correct_answers', 0)
    
    if questions_answered > 0:
        accuracy = correct / questions_answered
        current_diff = session_context.get('current_difficulty', 0.5)
        
        # Adjust difficulty
        if accuracy > 0.7:
            target_diff = min(1.0, current_diff + 0.1)
        elif accuracy < 0.4:
            target_diff = max(0.2, current_diff - 0.1)
        else:
            target_diff = current_diff
    else:
        target_diff = 0.5  # Start medium
    
    # Get user knowledge for topic weighting
    knowledge = db.query(UserKnowledge).filter_by(user_id=user_id).all()
    topic_weights = {}
    for k in knowledge:
        topic_weights[k.topic_idx] = 1.0 - k.mastery_level
    
    # Default weight for unseen topics
    for i in range(200):
        if i not in topic_weights:
            topic_weights[i] = 0.7
    
    # Find questions matching criteria
    available = db.query(Question).filter(
        Question.question_id.notin_(asked_ids),
        Question.difficulty.between(target_diff - 0.15, target_diff + 0.15)
    ).all()
    
    if not available:
        # Fallback: any unanswered
        available = db.query(Question).filter(
            Question.question_id.notin_(asked_ids)
        ).limit(50).all()
    
    # Filter by topic constraints
    valid = []
    for q in available:
        # Max 3 per topic
        if topic_counts.get(q.topic_idx, 0) < 3:
            valid.append(q)
    
    if not valid:
        valid = available  # Ignore constraint if necessary
    
    # Weighted random selection by topic weakness
    weights = [topic_weights.get(q.topic_idx, 0.5) for q in valid]
    total = sum(weights)
    if total == 0:
        return random.choice(valid)
    
    probs = [w/total for w in weights]
    selected = random.choices(valid, weights=probs, k=1)[0]
    
    return selected

# Import func for SQL random
from sqlalchemy.sql import func
