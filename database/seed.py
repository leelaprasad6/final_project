"""
Seed database with questions and content
"""
import json
import sys
sys.path.append('.')
from database.models import get_engine, get_session, init_database, Question, ContentLibrary

def seed_questions(db, json_path='data/final_6000.json'):
    """Load 6000 questions"""
    print("Loading questions...")

    with open(json_path, 'r', encoding='utf-8') as f:
        questions_data = json.load(f)

    # Dynamically build topic index mapping
    topic_map = {}
    current_idx = 0

    for q in questions_data:
        topic = q['topic']

        if topic not in topic_map:
            topic_map[topic] = current_idx
            current_idx += 1

        question = Question(
            question_id=q['question_id'],
            subject=q['subject'],
            topic=topic,
            topic_idx=topic_map[topic],  # Auto-generated
            difficulty=q['difficulty'],
            difficulty_level=q['difficulty_level'],
            question_text=q['question_text'],
            options=json.dumps(q['options']),
            correct_answer=q['correct_answer'],
            explanation=q.get('explanation', ''),
            estimated_time=q.get('estimated_time', 60)
        )

        db.add(question)

    db.commit()
    print(f"✅ Loaded {len(questions_data)} questions")

def seed_content(db, json_path='data/content_library.json'):
    """Load content library"""
    print("Loading content...")
    with open(json_path, 'r', encoding='utf-8') as f:
        content_data = json.load(f)
    
    for c in content_data:
        content = ContentLibrary(
            content_id=c['content_id'],
            subject=c['subject'],
            topic=c['topic'],
            topic_idx=c['topic_idx'],
            content_type=c['type'],
            title=c['title'],
            description=c.get('description', ''),
            url=c.get('url', ''),
            content=c.get('content', ''),
            duration_minutes=c.get('duration_minutes', 10),
            difficulty_level=c.get('difficulty_level', 1),
            rating=c.get('rating', 4.0)
        )
        db.add(content)
    
    db.commit()
    print(f"✅ Loaded {len(content_data)} content items")

if __name__ == "__main__":
    engine = get_engine()
    init_database(engine)
    db = get_session(engine)
    
    try:
        seed_questions(db)
        seed_content(db)
        print("✅ Database seeding complete!")
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()
