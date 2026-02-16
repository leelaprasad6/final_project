"""
SQLAlchemy Database Models
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_new_user = Column(Boolean, default=True)
    assessment_completed = Column(Boolean, default=False)
    
    metrics = relationship("UserMetrics", back_populates="user", uselist=False)
    knowledge = relationship("UserKnowledge", back_populates="user")
    sessions = relationship("QuizSession", back_populates="user")

class UserMetrics(Base):
    __tablename__ = 'user_metrics'
    user_id = Column(Integer, ForeignKey('users.user_id'), primary_key=True)
    overall_mastery = Column(Float, default=0.3)
    total_questions_answered = Column(Integer, default=0)
    total_correct_answers = Column(Integer, default=0)
    avg_accuracy = Column(Float, default=0.0)
    current_streak = Column(Integer, default=0)
    best_streak = Column(Integer, default=0)
    avg_engagement = Column(Float, default=0.5)
    topic_mastery_vector = Column(Text)
    user_learning_rate = Column(Float, default=0.5)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user = relationship("User", back_populates="metrics")

class UserKnowledge(Base):
    __tablename__ = 'user_knowledge'
    knowledge_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    subject = Column(String(50), nullable=False)
    topic = Column(String(100), nullable=False)
    topic_idx = Column(Integer, nullable=False)
    mastery_level = Column(Float, default=0.3)
    confidence = Column(Float, default=0.5)
    attempts = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    last_reviewed_at = Column(DateTime)
    review_count = Column(Integer, default=0)
    user = relationship("User", back_populates="knowledge")

class UserSubjectMastery(Base):
    __tablename__ = 'user_subject_mastery'
    subject_mastery_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    subject = Column(String(50), nullable=False)
    mastery_level = Column(Float, default=0.3)
    topics_completed = Column(Integer, default=0)
    questions_answered = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)

class Question(Base):
    __tablename__ = 'questions'
    question_id = Column(Integer, primary_key=True)
    subject = Column(String(50), nullable=False, index=True)
    topic = Column(String(100), nullable=False)
    topic_idx = Column(Integer, nullable=False, index=True)
    difficulty = Column(Float, nullable=False)
    difficulty_level = Column(Integer, nullable=False)
    question_text = Column(Text, nullable=False)
    options = Column(Text, nullable=False)
    correct_answer = Column(Integer, nullable=False)
    explanation = Column(Text)
    estimated_time = Column(Integer)

class QuizSession(Base):
    __tablename__ = 'quiz_sessions'
    session_id = Column(String(36), primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    session_type = Column(String(20), nullable=False)
    subject = Column(String(50))
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    questions_answered = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    target_questions = Column(Integer)
    is_completed = Column(Boolean, default=False)
    user = relationship("User", back_populates="sessions")
    responses = relationship("QuestionResponse", back_populates="session")

class QuestionResponse(Base):
    __tablename__ = 'question_responses'
    response_id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(36), ForeignKey('quiz_sessions.session_id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    question_id = Column(Integer, nullable=False)
    topic_idx = Column(Integer, nullable=False)
    subject = Column(String(50), nullable=False)
    difficulty = Column(Float, nullable=False)
    user_answer = Column(Integer)
    is_correct = Column(Boolean)
    time_taken = Column(Integer)
    answered_at = Column(DateTime, default=datetime.utcnow)
    session = relationship("QuizSession", back_populates="responses")

class ContentLibrary(Base):
    __tablename__ = 'content_library'
    content_id = Column(Integer, primary_key=True)
    subject = Column(String(50), nullable=False)
    topic = Column(String(100), nullable=False)
    topic_idx = Column(Integer, nullable=False, index=True)
    content_type = Column(String(20), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    url = Column(String(500))
    content = Column(Text)
    duration_minutes = Column(Integer)
    difficulty_level = Column(Integer)
    rating = Column(Float)

def get_engine(db_path='data/adaptive_quiz.db'):
    return create_engine(f'sqlite:///{db_path}', echo=False)

def get_session(engine):
    Session = sessionmaker(bind=engine)
    return Session()

def init_database(engine):
    Base.metadata.create_all(engine)
    print("✅ Database initialized")
