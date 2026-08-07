from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AiChats(Base):
    __tablename__ = "ai_chats"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    subject_id = Column(Integer, nullable=True)
    message = Column(String, nullable=True)
    is_user_message = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Certificates(Base):
    __tablename__ = "certificates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    course_id = Column(Integer, nullable=True)
    enrollment_id = Column(Integer, nullable=True)
    certificate_url = Column(String, nullable=True)
    issued_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CommunityComments(Base):
    __tablename__ = "community_comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer, nullable=True)
    author_id = Column(Integer, nullable=True)
    content = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CommunityPosts(Base):
    __tablename__ = "community_posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    author_id = Column(Integer, nullable=True)
    subject_id = Column(Integer, nullable=True)
    content = Column(String, nullable=True)
    media_url = Column(String, nullable=True)
    likes_count = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Courses(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    teacher_id = Column(Integer, nullable=True)
    subject_id = Column(Integer, nullable=True)
    title = Column(String)
    description = Column(String, nullable=True)
    education_level = Column(String, nullable=True)
    thumbnail_url = Column(String, nullable=True)
    is_published = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Enrollments(Base):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, nullable=True)
    course_id = Column(Integer, nullable=True)
    progress_percent = Column(Integer, nullable=True)
    is_completed = Column(Integer, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    certificate_issued = Column(Integer, nullable=True)
    certificate_url = Column(String, nullable=True)
    enrolled_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GameScores(Base):
    __tablename__ = "game_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    game_type = Column(String, nullable=True)
    score = Column(Integer, nullable=True)
    played_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Lessons(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, autoincrement=True)
    course_id = Column(Integer, nullable=True)
    title = Column(String)
    content = Column(String, nullable=True)
    lesson_order = Column(Integer, nullable=True)
    content_type = Column(String, nullable=True)
    media_url = Column(String, nullable=True)
    is_published = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LibraryBookmarks(Base):
    __tablename__ = "library_bookmarks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    resource_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LibraryResources(Base):
    __tablename__ = "library_resources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    author = Column(String, nullable=True)
    subject_id = Column(Integer, nullable=True)
    education_level = Column(String, nullable=True)
    category = Column(String, nullable=True)
    file_url = Column(String, nullable=True)
    thumbnail_url = Column(String, nullable=True)
    uploaded_by = Column(Integer, nullable=True)
    is_download_permitted = Column(Integer, nullable=True)
    file_type = Column(String, nullable=True)
    tags = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    message = Column(String, nullable=True)
    is_read = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class QuizAttempts(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quiz_id = Column(Integer, nullable=True)
    student_id = Column(Integer, nullable=True)
    score = Column(Integer, nullable=True)
    answers_payload = Column(String, nullable=True)
    passed = Column(Integer, nullable=True)
    attempted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class QuizQuestions(Base):
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quiz_id = Column(Integer, nullable=True)
    question_text = Column(String, nullable=True)
    question_type = Column(String, nullable=True)
    options_payload = Column(String, nullable=True)
    correct_answer = Column(String, nullable=True)
    explanation = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Quizzes(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    course_id = Column(Integer, nullable=True)
    subject_id = Column(Integer, nullable=True)
    created_by = Column(Integer, nullable=True)
    title = Column(String)
    passing_score = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Subjects(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    language_code = Column(String, nullable=True)
    icon_url = Column(String, nullable=True)
    description = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_by_admin_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    full_name = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    role = Column(String, nullable=True)
    education_level = Column(String, nullable=True)
    preferred_language = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    is_suspended = Column(Integer, nullable=True)
    dark_mode_enabled = Column(Integer, nullable=True)
    bio = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


