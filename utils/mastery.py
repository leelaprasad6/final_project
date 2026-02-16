"""
Mastery calculation utilities (Rule-based)
"""
import json
import numpy as np
from datetime import datetime
from scipy.stats import beta as beta_dist

def calculate_initial_mastery(responses_by_subject):
    """
    Calculate initial mastery from 30-question assessment
    3 questions per subject (levels 1, 3, 5)
    
    Returns: (overall_mastery, subject_masteries)
    """
    subject_results = {}
    
    for subject, responses in responses_by_subject.items():
        correct = sum(1 for r in responses if r['is_correct'])
        
        # Base mastery by correctness
        if correct == 3:
            base = 0.7
        elif correct == 2:
            base = 0.5
        elif correct == 1:
            base = 0.3
        else:
            base = 0.1
        
        # Difficulty adjustment
        for r in responses:
            if r['is_correct'] and r['difficulty'] > 0.8:
                base = min(1.0, base + 0.1)
            elif not r['is_correct'] and r['difficulty'] < 0.3:
                base = max(0.0, base - 0.05)
        
        subject_results[subject] = base
    
    overall = np.mean(list(subject_results.values()))
    return overall, subject_results

def calculate_topic_mastery(knowledge, new_responses):
    """
    Update topic mastery with Bayesian confidence
    
    Formula:
    mastery = 0.4*accuracy + 0.3*difficulty + 0.2*consistency + 0.1*recency
    confidence = Beta(correct+1, wrong+1).mean()
    """
    # Apply knowledge decay
    if knowledge.last_reviewed_at:
        days_inactive = (datetime.utcnow() - knowledge.last_reviewed_at).days
        decay = np.exp(-0.05 * days_inactive)
        knowledge.mastery_level *= decay
    
    total_attempts = knowledge.attempts + len(new_responses)
    total_correct = knowledge.correct_answers + sum(1 for r in new_responses if r['is_correct'])
    
    # 1. Accuracy weighted
    correct_diffs = [r['difficulty'] for r in new_responses if r['is_correct']]
    if correct_diffs:
        accuracy_weighted = sum(correct_diffs) / len(new_responses)
    else:
        accuracy_weighted = 0.0
    
    # Blend with historical
    if total_attempts > len(new_responses):
        hist_acc = knowledge.correct_answers / knowledge.attempts
        accuracy_weighted = 0.7 * accuracy_weighted + 0.3 * hist_acc
    
    # 2. Difficulty weighted
    avg_correct_diff = np.mean(correct_diffs) if correct_diffs else 0.3
    
    # 3. Consistency (streak)
    streak = 0
    for r in reversed(new_responses):
        if r['is_correct']:
            streak += 1
        else:
            break
    consistency = min(1.0, streak / 5.0)
    
    # 4. Recency bonus
    recency_bonus = 1.0  # Just practiced
    
    # Combined
    mastery = (
        0.4 * accuracy_weighted +
        0.3 * avg_correct_diff +
        0.2 * consistency +
        0.1 * recency_bonus
    )
    
    # Bayesian confidence
    alpha = total_correct + 1
    beta_param = (total_attempts - total_correct) + 1
    confidence = beta_dist.mean(a=alpha, b=beta_param)
    
    return min(1.0, max(0.0, mastery)), confidence

def update_topic_mastery_vector(db, user_id):
    """Build topic mastery vector [200 values] - OPTIMIZED single query"""
    from database.models import UserKnowledge
    
    # Single query instead of 200
    knowledge_map = {
        k.topic_idx: k.mastery_level
        for k in db.query(UserKnowledge.topic_idx, UserKnowledge.mastery_level)
                  .filter_by(user_id=user_id)
                  .all()
    }
    
    # Build vector in memory
    topic_vector = [knowledge_map.get(i, 0.3) for i in range(200)]
    return json.dumps(topic_vector)
