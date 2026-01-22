from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text, Float, DateTime, Date
from sqlalchemy.orm import declarative_base
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

Base = declarative_base()

class User(Base):
    """User accounts (students and admins)"""
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True)
    student_id = Column(String(20), unique=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    
    password_hash = Column(String(200), nullable=False)
    
    is_admin = Column(Boolean, default=False)
    role = Column(String(20), default='student')  # 'college_admin', 'dept_admin', 'student'
    
    # Student-specific fields
    sex = Column(String(10), default='Not Specified')
    age = Column(Integer, default=0)
    department = Column(String(100), default='Undeclared')
    year = Column(String(20), default='Freshman')
    username = Column(String(50), unique=True, nullable=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class ExamPeriod(Base):
    """Global exam periods set by College Admin"""
    __tablename__ = 'exam_period'
    id = Column(Integer, primary_key=True)
    exam_type = Column(String(20), unique=True)  # 'midterm' or 'final'
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)


class ChatHistory(Base):
    """Chat conversation history"""
    __tablename__ = 'chat_history'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    message = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    intent = Column(String(50), default='unknown')
    confidence = Column(Float, default=0.0)
    source = Column(String(20), default='ml')
    timestamp = Column(DateTime, default=datetime.utcnow)


class StudentData(Base):
    """Student academic information"""
    __tablename__ = 'student_data'
    id = Column(Integer, primary_key=True)
    student_id = Column(String(20), unique=True)
    full_name = Column(String(100))
    email = Column(String(120))
    gpa = Column(Float, default=0.0)
    fees_due = Column(Integer, default=0)
    courses = Column(String(200))
    next_exam = Column(String(100))
    department = Column(String(50))
    current_year = Column(String(20))
    current_semester = Column(String(10), default='I')
    age = Column(Integer, default=0)
    sex = Column(String(20), default='Not Specified')


class UnansweredQuery(Base):
    """Queries the bot couldn't answer (for learning)"""
    __tablename__ = 'unanswered_query'
    id = Column(Integer, primary_key=True)
    question = Column(String(200), nullable=False)
    count = Column(Integer, default=1)
    timestamp = Column(DateTime, default=datetime.utcnow)
    resolved = Column(Boolean, default=False)
