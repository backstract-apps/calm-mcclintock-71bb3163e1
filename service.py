from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_enrollments(
    request: Request,
    db: Session,
):

    query = db.query(models.Enrollments)

    enrollments_all = query.all()
    enrollments_all = (
        [new_data.to_dict() for new_data in enrollments_all]
        if enrollments_all
        else enrollments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"enrollments_all": enrollments_all},
    }
    return res


async def get_enrollments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Enrollments)
    query = query.filter(and_(models.Enrollments.id == id))

    enrollments_one = query.first()

    enrollments_one = (
        (
            enrollments_one.to_dict()
            if hasattr(enrollments_one, "to_dict")
            else vars(enrollments_one)
        )
        if enrollments_one
        else enrollments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"enrollments_one": enrollments_one},
    }
    return res


async def post_enrollments(
    request: Request,
    db: Session,
    raw_data: schemas.PostEnrollments,
):
    student_id: Union[int, float] = raw_data.student_id
    course_id: Union[int, float] = raw_data.course_id
    progress_percent: Union[int, float] = raw_data.progress_percent
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    certificate_issued: Union[int, float] = raw_data.certificate_issued
    certificate_url: str = raw_data.certificate_url
    enrolled_at_dt: str = convert_to_datetime(raw_data.enrolled_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "course_id": course_id,
        "student_id": student_id,
        "is_completed": is_completed,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "enrolled_at_dt": enrolled_at_dt,
        "certificate_url": certificate_url,
        "completed_at_dt": completed_at_dt,
        "progress_percent": progress_percent,
        "certificate_issued": certificate_issued,
    }
    new_enrollments = models.Enrollments(**record_to_be_added)
    db.add(new_enrollments)
    db.commit()
    db.refresh(new_enrollments)
    enrollments_inserted_record = new_enrollments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"enrollments_inserted_record": enrollments_inserted_record},
    }
    return res


async def get_courses(
    request: Request,
    db: Session,
):

    query = db.query(models.Courses)

    courses_all = query.all()
    courses_all = (
        [new_data.to_dict() for new_data in courses_all] if courses_all else courses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_all": courses_all},
    }
    return res


async def get_courses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Courses)
    query = query.filter(and_(models.Courses.id == id))

    courses_one = query.first()

    courses_one = (
        (
            courses_one.to_dict()
            if hasattr(courses_one, "to_dict")
            else vars(courses_one)
        )
        if courses_one
        else courses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_one": courses_one},
    }
    return res


async def post_courses(
    request: Request,
    db: Session,
    raw_data: schemas.PostCourses,
):
    teacher_id: Union[int, float] = raw_data.teacher_id
    subject_id: Union[int, float] = raw_data.subject_id
    title: str = raw_data.title
    description: str = raw_data.description
    education_level: str = raw_data.education_level
    thumbnail_url: str = raw_data.thumbnail_url
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "subject_id": subject_id,
        "teacher_id": teacher_id,
        "description": description,
        "is_published": is_published,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "updated_at_dt": updated_at_dt,
        "education_level": education_level,
    }
    new_courses = models.Courses(**record_to_be_added)
    db.add(new_courses)
    db.commit()
    db.refresh(new_courses)
    courses_inserted_record = new_courses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_inserted_record": courses_inserted_record},
    }
    return res


async def get_library_resources(
    request: Request,
    db: Session,
):

    query = db.query(models.LibraryResources)

    library_resources_all = query.all()
    library_resources_all = (
        [new_data.to_dict() for new_data in library_resources_all]
        if library_resources_all
        else library_resources_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"library_resources_all": library_resources_all},
    }
    return res


async def get_library_resources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LibraryResources)
    query = query.filter(and_(models.LibraryResources.id == id))

    library_resources_one = query.first()

    library_resources_one = (
        (
            library_resources_one.to_dict()
            if hasattr(library_resources_one, "to_dict")
            else vars(library_resources_one)
        )
        if library_resources_one
        else library_resources_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"library_resources_one": library_resources_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def get_quiz_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.QuizQuestions)

    quiz_questions_all = query.all()
    quiz_questions_all = (
        [new_data.to_dict() for new_data in quiz_questions_all]
        if quiz_questions_all
        else quiz_questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_questions_all": quiz_questions_all},
    }
    return res


async def get_quiz_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizQuestions)
    query = query.filter(and_(models.QuizQuestions.id == id))

    quiz_questions_one = query.first()

    quiz_questions_one = (
        (
            quiz_questions_one.to_dict()
            if hasattr(quiz_questions_one, "to_dict")
            else vars(quiz_questions_one)
        )
        if quiz_questions_one
        else quiz_questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_questions_one": quiz_questions_one},
    }
    return res


async def get_lessons(
    request: Request,
    db: Session,
):

    query = db.query(models.Lessons)

    lessons_all = query.all()
    lessons_all = (
        [new_data.to_dict() for new_data in lessons_all] if lessons_all else lessons_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lessons_all": lessons_all},
    }
    return res


async def get_lessons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Lessons)
    query = query.filter(and_(models.Lessons.id == id))

    lessons_one = query.first()

    lessons_one = (
        (
            lessons_one.to_dict()
            if hasattr(lessons_one, "to_dict")
            else vars(lessons_one)
        )
        if lessons_one
        else lessons_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lessons_one": lessons_one},
    }
    return res


async def post_lessons(
    request: Request,
    db: Session,
    raw_data: schemas.PostLessons,
):
    course_id: Union[int, float] = raw_data.course_id
    title: str = raw_data.title
    content: str = raw_data.content
    lesson_order: Union[int, float] = raw_data.lesson_order
    content_type: str = raw_data.content_type
    media_url: str = raw_data.media_url
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "content": content,
        "course_id": course_id,
        "media_url": media_url,
        "content_type": content_type,
        "is_published": is_published,
        "lesson_order": lesson_order,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_lessons = models.Lessons(**record_to_be_added)
    db.add(new_lessons)
    db.commit()
    db.refresh(new_lessons)
    lessons_inserted_record = new_lessons.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lessons_inserted_record": lessons_inserted_record},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    role: str = raw_data.role
    education_level: str = raw_data.education_level
    preferred_language: str = raw_data.preferred_language
    is_active: Union[int, float] = raw_data.is_active
    is_suspended: Union[int, float] = raw_data.is_suspended
    dark_mode_enabled: Union[int, float] = raw_data.dark_mode_enabled
    bio: str = raw_data.bio
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "role": role,
        "user_id": user_id,
        "full_name": full_name,
        "is_active": is_active,
        "avatar_url": avatar_url,
        "is_suspended": is_suspended,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "education_level": education_level,
        "dark_mode_enabled": dark_mode_enabled,
        "preferred_language": preferred_language,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    role: str = raw_data.role
    education_level: str = raw_data.education_level
    preferred_language: str = raw_data.preferred_language
    is_active: Union[int, float] = raw_data.is_active
    is_suspended: Union[int, float] = raw_data.is_suspended
    dark_mode_enabled: Union[int, float] = raw_data.dark_mode_enabled
    bio: str = raw_data.bio
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "role": role,
            "user_id": user_id,
            "full_name": full_name,
            "is_active": is_active,
            "avatar_url": avatar_url,
            "is_suspended": is_suspended,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "education_level": education_level,
            "dark_mode_enabled": dark_mode_enabled,
            "preferred_language": preferred_language,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def put_courses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCoursesId,
):
    id: str = raw_data.id
    teacher_id: Union[int, float] = raw_data.teacher_id
    subject_id: Union[int, float] = raw_data.subject_id
    title: str = raw_data.title
    description: str = raw_data.description
    education_level: str = raw_data.education_level
    thumbnail_url: str = raw_data.thumbnail_url
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Courses)
    query = query.filter(and_(models.Courses.id == id))
    courses_edited_record = query.first()

    if courses_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "subject_id": subject_id,
            "teacher_id": teacher_id,
            "description": description,
            "is_published": is_published,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "updated_at_dt": updated_at_dt,
            "education_level": education_level,
        }.items():
            setattr(courses_edited_record, key, value)

        db.commit()

        db.refresh(courses_edited_record)

        courses_edited_record = (
            courses_edited_record.to_dict()
            if hasattr(courses_edited_record, "to_dict")
            else vars(courses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_edited_record": courses_edited_record},
    }
    return res


async def delete_courses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Courses)
    query = query.filter(and_(models.Courses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        courses_deleted = record_to_delete.to_dict()
    else:
        courses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_deleted": courses_deleted},
    }
    return res


async def get_quiz_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.QuizAttempts)

    quiz_attempts_all = query.all()
    quiz_attempts_all = (
        [new_data.to_dict() for new_data in quiz_attempts_all]
        if quiz_attempts_all
        else quiz_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_all": quiz_attempts_all},
    }
    return res


async def get_quiz_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizAttempts)
    query = query.filter(and_(models.QuizAttempts.id == id))

    quiz_attempts_one = query.first()

    quiz_attempts_one = (
        (
            quiz_attempts_one.to_dict()
            if hasattr(quiz_attempts_one, "to_dict")
            else vars(quiz_attempts_one)
        )
        if quiz_attempts_one
        else quiz_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_one": quiz_attempts_one},
    }
    return res


async def post_quiz_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuizAttempts,
):
    quiz_id: Union[int, float] = raw_data.quiz_id
    student_id: Union[int, float] = raw_data.student_id
    score: Union[int, float] = raw_data.score
    answers_payload: str = raw_data.answers_payload
    passed: Union[int, float] = raw_data.passed
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    record_to_be_added = {
        "score": score,
        "passed": passed,
        "quiz_id": quiz_id,
        "student_id": student_id,
        "answers_payload": answers_payload,
        "attempted_at_dt": attempted_at_dt,
    }
    new_quiz_attempts = models.QuizAttempts(**record_to_be_added)
    db.add(new_quiz_attempts)
    db.commit()
    db.refresh(new_quiz_attempts)
    quiz_attempts_inserted_record = new_quiz_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_inserted_record": quiz_attempts_inserted_record},
    }
    return res


async def post_library_resources(
    request: Request,
    db: Session,
    raw_data: schemas.PostLibraryResources,
):
    title: str = raw_data.title
    author: str = raw_data.author
    subject_id: Union[int, float] = raw_data.subject_id
    education_level: str = raw_data.education_level
    category: str = raw_data.category
    file_url: str = raw_data.file_url
    thumbnail_url: str = raw_data.thumbnail_url
    uploaded_by: Union[int, float] = raw_data.uploaded_by
    is_download_permitted: Union[int, float] = raw_data.is_download_permitted
    file_type: str = raw_data.file_type
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tags": tags,
        "title": title,
        "author": author,
        "category": category,
        "file_url": file_url,
        "file_type": file_type,
        "subject_id": subject_id,
        "uploaded_by": uploaded_by,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "education_level": education_level,
        "is_download_permitted": is_download_permitted,
    }
    new_library_resources = models.LibraryResources(**record_to_be_added)
    db.add(new_library_resources)
    db.commit()
    db.refresh(new_library_resources)
    library_resources_inserted_record = new_library_resources.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "library_resources_inserted_record": library_resources_inserted_record
        },
    }
    return res


async def get_ai_chats(
    request: Request,
    db: Session,
):

    query = db.query(models.AiChats)

    ai_chats_all = query.all()
    ai_chats_all = (
        [new_data.to_dict() for new_data in ai_chats_all]
        if ai_chats_all
        else ai_chats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chats_all": ai_chats_all},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def put_library_resources_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLibraryResourcesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    author: str = raw_data.author
    subject_id: Union[int, float] = raw_data.subject_id
    education_level: str = raw_data.education_level
    category: str = raw_data.category
    file_url: str = raw_data.file_url
    thumbnail_url: str = raw_data.thumbnail_url
    uploaded_by: Union[int, float] = raw_data.uploaded_by
    is_download_permitted: Union[int, float] = raw_data.is_download_permitted
    file_type: str = raw_data.file_type
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LibraryResources)
    query = query.filter(and_(models.LibraryResources.id == id))
    library_resources_edited_record = query.first()

    if library_resources_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "title": title,
            "author": author,
            "category": category,
            "file_url": file_url,
            "file_type": file_type,
            "subject_id": subject_id,
            "uploaded_by": uploaded_by,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "education_level": education_level,
            "is_download_permitted": is_download_permitted,
        }.items():
            setattr(library_resources_edited_record, key, value)

        db.commit()

        db.refresh(library_resources_edited_record)

        library_resources_edited_record = (
            library_resources_edited_record.to_dict()
            if hasattr(library_resources_edited_record, "to_dict")
            else vars(library_resources_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"library_resources_edited_record": library_resources_edited_record},
    }
    return res


async def delete_library_resources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LibraryResources)
    query = query.filter(and_(models.LibraryResources.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        library_resources_deleted = record_to_delete.to_dict()
    else:
        library_resources_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"library_resources_deleted": library_resources_deleted},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def put_lessons_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLessonsId,
):
    id: str = raw_data.id
    course_id: Union[int, float] = raw_data.course_id
    title: str = raw_data.title
    content: str = raw_data.content
    lesson_order: Union[int, float] = raw_data.lesson_order
    content_type: str = raw_data.content_type
    media_url: str = raw_data.media_url
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Lessons)
    query = query.filter(and_(models.Lessons.id == id))
    lessons_edited_record = query.first()

    if lessons_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "content": content,
            "course_id": course_id,
            "media_url": media_url,
            "content_type": content_type,
            "is_published": is_published,
            "lesson_order": lesson_order,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(lessons_edited_record, key, value)

        db.commit()

        db.refresh(lessons_edited_record)

        lessons_edited_record = (
            lessons_edited_record.to_dict()
            if hasattr(lessons_edited_record, "to_dict")
            else vars(lessons_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lessons_edited_record": lessons_edited_record},
    }
    return res


async def delete_lessons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Lessons)
    query = query.filter(and_(models.Lessons.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        lessons_deleted = record_to_delete.to_dict()
    else:
        lessons_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lessons_deleted": lessons_deleted},
    }
    return res


async def get_subjects(
    request: Request,
    db: Session,
):

    query = db.query(models.Subjects)

    subjects_all = query.all()
    subjects_all = (
        [new_data.to_dict() for new_data in subjects_all]
        if subjects_all
        else subjects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_all": subjects_all},
    }
    return res


async def get_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))

    subjects_one = query.first()

    subjects_one = (
        (
            subjects_one.to_dict()
            if hasattr(subjects_one, "to_dict")
            else vars(subjects_one)
        )
        if subjects_one
        else subjects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_one": subjects_one},
    }
    return res


async def post_subjects(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubjects,
):
    name: str = raw_data.name
    language_code: str = raw_data.language_code
    icon_url: str = raw_data.icon_url
    description: str = raw_data.description
    is_active: Union[int, float] = raw_data.is_active
    created_by_admin_id: Union[int, float] = raw_data.created_by_admin_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "icon_url": icon_url,
        "is_active": is_active,
        "description": description,
        "created_at_dt": created_at_dt,
        "language_code": language_code,
        "created_by_admin_id": created_by_admin_id,
    }
    new_subjects = models.Subjects(**record_to_be_added)
    db.add(new_subjects)
    db.commit()
    db.refresh(new_subjects)
    subjects_inserted_record = new_subjects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_inserted_record": subjects_inserted_record},
    }
    return res


async def post_quiz_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuizQuestions,
):
    quiz_id: Union[int, float] = raw_data.quiz_id
    question_text: str = raw_data.question_text
    question_type: str = raw_data.question_type
    options_payload: str = raw_data.options_payload
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "quiz_id": quiz_id,
        "explanation": explanation,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
        "question_type": question_type,
        "correct_answer": correct_answer,
        "options_payload": options_payload,
    }
    new_quiz_questions = models.QuizQuestions(**record_to_be_added)
    db.add(new_quiz_questions)
    db.commit()
    db.refresh(new_quiz_questions)
    quiz_questions_inserted_record = new_quiz_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_questions_inserted_record": quiz_questions_inserted_record},
    }
    return res


async def put_quiz_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuizQuestionsId,
):
    id: str = raw_data.id
    quiz_id: Union[int, float] = raw_data.quiz_id
    question_text: str = raw_data.question_text
    question_type: str = raw_data.question_type
    options_payload: str = raw_data.options_payload
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.QuizQuestions)
    query = query.filter(and_(models.QuizQuestions.id == id))
    quiz_questions_edited_record = query.first()

    if quiz_questions_edited_record:
        for key, value in {
            "id": id,
            "quiz_id": quiz_id,
            "explanation": explanation,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
            "question_type": question_type,
            "correct_answer": correct_answer,
            "options_payload": options_payload,
        }.items():
            setattr(quiz_questions_edited_record, key, value)

        db.commit()

        db.refresh(quiz_questions_edited_record)

        quiz_questions_edited_record = (
            quiz_questions_edited_record.to_dict()
            if hasattr(quiz_questions_edited_record, "to_dict")
            else vars(quiz_questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_questions_edited_record": quiz_questions_edited_record},
    }
    return res


async def delete_quiz_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizQuestions)
    query = query.filter(and_(models.QuizQuestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quiz_questions_deleted = record_to_delete.to_dict()
    else:
        quiz_questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_questions_deleted": quiz_questions_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """L4qG6ZeNSgTCHd249gl9eTJrjkjg9ykep0wCBoU0eX8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_ai_chats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiChats)
    query = query.filter(and_(models.AiChats.id == id))

    ai_chats_one = query.first()

    ai_chats_one = (
        (
            ai_chats_one.to_dict()
            if hasattr(ai_chats_one, "to_dict")
            else vars(ai_chats_one)
        )
        if ai_chats_one
        else ai_chats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chats_one": ai_chats_one},
    }
    return res


async def post_ai_chats(
    request: Request,
    db: Session,
    raw_data: schemas.PostAiChats,
):
    user_id: Union[int, float] = raw_data.user_id
    subject_id: Union[int, float] = raw_data.subject_id
    message: str = raw_data.message
    is_user_message: Union[int, float] = raw_data.is_user_message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "message": message,
        "user_id": user_id,
        "subject_id": subject_id,
        "created_at_dt": created_at_dt,
        "is_user_message": is_user_message,
    }
    new_ai_chats = models.AiChats(**record_to_be_added)
    db.add(new_ai_chats)
    db.commit()
    db.refresh(new_ai_chats)
    ai_chats_inserted_record = new_ai_chats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chats_inserted_record": ai_chats_inserted_record},
    }
    return res


async def put_ai_chats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAiChatsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    subject_id: Union[int, float] = raw_data.subject_id
    message: str = raw_data.message
    is_user_message: Union[int, float] = raw_data.is_user_message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AiChats)
    query = query.filter(and_(models.AiChats.id == id))
    ai_chats_edited_record = query.first()

    if ai_chats_edited_record:
        for key, value in {
            "id": id,
            "message": message,
            "user_id": user_id,
            "subject_id": subject_id,
            "created_at_dt": created_at_dt,
            "is_user_message": is_user_message,
        }.items():
            setattr(ai_chats_edited_record, key, value)

        db.commit()

        db.refresh(ai_chats_edited_record)

        ai_chats_edited_record = (
            ai_chats_edited_record.to_dict()
            if hasattr(ai_chats_edited_record, "to_dict")
            else vars(ai_chats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chats_edited_record": ai_chats_edited_record},
    }
    return res


async def delete_ai_chats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiChats)
    query = query.filter(and_(models.AiChats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ai_chats_deleted = record_to_delete.to_dict()
    else:
        ai_chats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chats_deleted": ai_chats_deleted},
    }
    return res


async def get_community_comments(
    request: Request,
    db: Session,
):

    query = db.query(models.CommunityComments)

    community_comments_all = query.all()
    community_comments_all = (
        [new_data.to_dict() for new_data in community_comments_all]
        if community_comments_all
        else community_comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_comments_all": community_comments_all},
    }
    return res


async def get_community_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommunityComments)
    query = query.filter(and_(models.CommunityComments.id == id))

    community_comments_one = query.first()

    community_comments_one = (
        (
            community_comments_one.to_dict()
            if hasattr(community_comments_one, "to_dict")
            else vars(community_comments_one)
        )
        if community_comments_one
        else community_comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_comments_one": community_comments_one},
    }
    return res


async def get_game_scores(
    request: Request,
    db: Session,
):

    query = db.query(models.GameScores)

    game_scores_all = query.all()
    game_scores_all = (
        [new_data.to_dict() for new_data in game_scores_all]
        if game_scores_all
        else game_scores_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_scores_all": game_scores_all},
    }
    return res


async def post_community_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostCommunityComments,
):
    post_id: Union[int, float] = raw_data.post_id
    author_id: Union[int, float] = raw_data.author_id
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "post_id": post_id,
        "author_id": author_id,
        "created_at_dt": created_at_dt,
    }
    new_community_comments = models.CommunityComments(**record_to_be_added)
    db.add(new_community_comments)
    db.commit()
    db.refresh(new_community_comments)
    community_comments_inserted_record = new_community_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "community_comments_inserted_record": community_comments_inserted_record
        },
    }
    return res


async def get_game_scores_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameScores)
    query = query.filter(and_(models.GameScores.id == id))

    game_scores_one = query.first()

    game_scores_one = (
        (
            game_scores_one.to_dict()
            if hasattr(game_scores_one, "to_dict")
            else vars(game_scores_one)
        )
        if game_scores_one
        else game_scores_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_scores_one": game_scores_one},
    }
    return res


async def put_community_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommunityCommentsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    author_id: Union[int, float] = raw_data.author_id
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CommunityComments)
    query = query.filter(and_(models.CommunityComments.id == id))
    community_comments_edited_record = query.first()

    if community_comments_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "post_id": post_id,
            "author_id": author_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(community_comments_edited_record, key, value)

        db.commit()

        db.refresh(community_comments_edited_record)

        community_comments_edited_record = (
            community_comments_edited_record.to_dict()
            if hasattr(community_comments_edited_record, "to_dict")
            else vars(community_comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_comments_edited_record": community_comments_edited_record},
    }
    return res


async def post_game_scores(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameScores,
):
    user_id: Union[int, float] = raw_data.user_id
    game_type: str = raw_data.game_type
    score: Union[int, float] = raw_data.score
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)

    record_to_be_added = {
        "score": score,
        "user_id": user_id,
        "game_type": game_type,
        "played_at_dt": played_at_dt,
    }
    new_game_scores = models.GameScores(**record_to_be_added)
    db.add(new_game_scores)
    db.commit()
    db.refresh(new_game_scores)
    game_scores_inserted_record = new_game_scores.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_scores_inserted_record": game_scores_inserted_record},
    }
    return res


async def put_game_scores_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameScoresId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    game_type: str = raw_data.game_type
    score: Union[int, float] = raw_data.score
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)

    query = db.query(models.GameScores)
    query = query.filter(and_(models.GameScores.id == id))
    game_scores_edited_record = query.first()

    if game_scores_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "user_id": user_id,
            "game_type": game_type,
            "played_at_dt": played_at_dt,
        }.items():
            setattr(game_scores_edited_record, key, value)

        db.commit()

        db.refresh(game_scores_edited_record)

        game_scores_edited_record = (
            game_scores_edited_record.to_dict()
            if hasattr(game_scores_edited_record, "to_dict")
            else vars(game_scores_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_scores_edited_record": game_scores_edited_record},
    }
    return res


async def delete_game_scores_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameScores)
    query = query.filter(and_(models.GameScores.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_scores_deleted = record_to_delete.to_dict()
    else:
        game_scores_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_scores_deleted": game_scores_deleted},
    }
    return res


async def get_community_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.CommunityPosts)

    community_posts_all = query.all()
    community_posts_all = (
        [new_data.to_dict() for new_data in community_posts_all]
        if community_posts_all
        else community_posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_posts_all": community_posts_all},
    }
    return res


async def get_community_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommunityPosts)
    query = query.filter(and_(models.CommunityPosts.id == id))

    community_posts_one = query.first()

    community_posts_one = (
        (
            community_posts_one.to_dict()
            if hasattr(community_posts_one, "to_dict")
            else vars(community_posts_one)
        )
        if community_posts_one
        else community_posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_posts_one": community_posts_one},
    }
    return res


async def post_community_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostCommunityPosts,
):
    author_id: Union[int, float] = raw_data.author_id
    subject_id: Union[int, float] = raw_data.subject_id
    content: str = raw_data.content
    media_url: str = raw_data.media_url
    likes_count: Union[int, float] = raw_data.likes_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "content": content,
        "author_id": author_id,
        "media_url": media_url,
        "subject_id": subject_id,
        "likes_count": likes_count,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_community_posts = models.CommunityPosts(**record_to_be_added)
    db.add(new_community_posts)
    db.commit()
    db.refresh(new_community_posts)
    community_posts_inserted_record = new_community_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_posts_inserted_record": community_posts_inserted_record},
    }
    return res


async def put_community_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommunityPostsId,
):
    id: str = raw_data.id
    author_id: Union[int, float] = raw_data.author_id
    subject_id: Union[int, float] = raw_data.subject_id
    content: str = raw_data.content
    media_url: str = raw_data.media_url
    likes_count: Union[int, float] = raw_data.likes_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CommunityPosts)
    query = query.filter(and_(models.CommunityPosts.id == id))
    community_posts_edited_record = query.first()

    if community_posts_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "author_id": author_id,
            "media_url": media_url,
            "subject_id": subject_id,
            "likes_count": likes_count,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(community_posts_edited_record, key, value)

        db.commit()

        db.refresh(community_posts_edited_record)

        community_posts_edited_record = (
            community_posts_edited_record.to_dict()
            if hasattr(community_posts_edited_record, "to_dict")
            else vars(community_posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_posts_edited_record": community_posts_edited_record},
    }
    return res


async def delete_community_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommunityPosts)
    query = query.filter(and_(models.CommunityPosts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        community_posts_deleted = record_to_delete.to_dict()
    else:
        community_posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_posts_deleted": community_posts_deleted},
    }
    return res


async def delete_community_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommunityComments)
    query = query.filter(and_(models.CommunityComments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        community_comments_deleted = record_to_delete.to_dict()
    else:
        community_comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_comments_deleted": community_comments_deleted},
    }
    return res


async def get_certificates(
    request: Request,
    db: Session,
):

    query = db.query(models.Certificates)

    certificates_all = query.all()
    certificates_all = (
        [new_data.to_dict() for new_data in certificates_all]
        if certificates_all
        else certificates_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"certificates_all": certificates_all},
    }
    return res


async def get_certificates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Certificates)
    query = query.filter(and_(models.Certificates.id == id))

    certificates_one = query.first()

    certificates_one = (
        (
            certificates_one.to_dict()
            if hasattr(certificates_one, "to_dict")
            else vars(certificates_one)
        )
        if certificates_one
        else certificates_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"certificates_one": certificates_one},
    }
    return res


async def post_certificates(
    request: Request,
    db: Session,
    raw_data: schemas.PostCertificates,
):
    user_id: Union[int, float] = raw_data.user_id
    course_id: Union[int, float] = raw_data.course_id
    enrollment_id: Union[int, float] = raw_data.enrollment_id
    certificate_url: str = raw_data.certificate_url
    issued_at_dt: str = convert_to_datetime(raw_data.issued_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "course_id": course_id,
        "issued_at_dt": issued_at_dt,
        "enrollment_id": enrollment_id,
        "certificate_url": certificate_url,
    }
    new_certificates = models.Certificates(**record_to_be_added)
    db.add(new_certificates)
    db.commit()
    db.refresh(new_certificates)
    certificates_inserted_record = new_certificates.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"certificates_inserted_record": certificates_inserted_record},
    }
    return res


async def put_certificates_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCertificatesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    course_id: Union[int, float] = raw_data.course_id
    enrollment_id: Union[int, float] = raw_data.enrollment_id
    certificate_url: str = raw_data.certificate_url
    issued_at_dt: str = convert_to_datetime(raw_data.issued_at_dt)

    query = db.query(models.Certificates)
    query = query.filter(and_(models.Certificates.id == id))
    certificates_edited_record = query.first()

    if certificates_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "course_id": course_id,
            "issued_at_dt": issued_at_dt,
            "enrollment_id": enrollment_id,
            "certificate_url": certificate_url,
        }.items():
            setattr(certificates_edited_record, key, value)

        db.commit()

        db.refresh(certificates_edited_record)

        certificates_edited_record = (
            certificates_edited_record.to_dict()
            if hasattr(certificates_edited_record, "to_dict")
            else vars(certificates_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"certificates_edited_record": certificates_edited_record},
    }
    return res


async def delete_certificates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Certificates)
    query = query.filter(and_(models.Certificates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        certificates_deleted = record_to_delete.to_dict()
    else:
        certificates_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"certificates_deleted": certificates_deleted},
    }
    return res


async def put_quiz_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuizAttemptsId,
):
    id: str = raw_data.id
    quiz_id: Union[int, float] = raw_data.quiz_id
    student_id: Union[int, float] = raw_data.student_id
    score: Union[int, float] = raw_data.score
    answers_payload: str = raw_data.answers_payload
    passed: Union[int, float] = raw_data.passed
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    query = db.query(models.QuizAttempts)
    query = query.filter(and_(models.QuizAttempts.id == id))
    quiz_attempts_edited_record = query.first()

    if quiz_attempts_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "passed": passed,
            "quiz_id": quiz_id,
            "student_id": student_id,
            "answers_payload": answers_payload,
            "attempted_at_dt": attempted_at_dt,
        }.items():
            setattr(quiz_attempts_edited_record, key, value)

        db.commit()

        db.refresh(quiz_attempts_edited_record)

        quiz_attempts_edited_record = (
            quiz_attempts_edited_record.to_dict()
            if hasattr(quiz_attempts_edited_record, "to_dict")
            else vars(quiz_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_edited_record": quiz_attempts_edited_record},
    }
    return res


async def delete_quiz_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizAttempts)
    query = query.filter(and_(models.QuizAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quiz_attempts_deleted = record_to_delete.to_dict()
    else:
        quiz_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_deleted": quiz_attempts_deleted},
    }
    return res


async def get_quizzes(
    request: Request,
    db: Session,
):

    query = db.query(models.Quizzes)

    quizzes_all = query.all()
    quizzes_all = (
        [new_data.to_dict() for new_data in quizzes_all] if quizzes_all else quizzes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_all": quizzes_all},
    }
    return res


async def get_quizzes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quizzes)
    query = query.filter(and_(models.Quizzes.id == id))

    quizzes_one = query.first()

    quizzes_one = (
        (
            quizzes_one.to_dict()
            if hasattr(quizzes_one, "to_dict")
            else vars(quizzes_one)
        )
        if quizzes_one
        else quizzes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_one": quizzes_one},
    }
    return res


async def get_library_bookmarks(
    request: Request,
    db: Session,
):

    query = db.query(models.LibraryBookmarks)

    library_bookmarks_all = query.all()
    library_bookmarks_all = (
        [new_data.to_dict() for new_data in library_bookmarks_all]
        if library_bookmarks_all
        else library_bookmarks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"library_bookmarks_all": library_bookmarks_all},
    }
    return res


async def get_library_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LibraryBookmarks)
    query = query.filter(and_(models.LibraryBookmarks.id == id))

    library_bookmarks_one = query.first()

    library_bookmarks_one = (
        (
            library_bookmarks_one.to_dict()
            if hasattr(library_bookmarks_one, "to_dict")
            else vars(library_bookmarks_one)
        )
        if library_bookmarks_one
        else library_bookmarks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"library_bookmarks_one": library_bookmarks_one},
    }
    return res


async def post_quizzes(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuizzes,
):
    course_id: Union[int, float] = raw_data.course_id
    subject_id: Union[int, float] = raw_data.subject_id
    created_by: Union[int, float] = raw_data.created_by
    title: str = raw_data.title
    passing_score: Union[int, float] = raw_data.passing_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "course_id": course_id,
        "created_by": created_by,
        "subject_id": subject_id,
        "created_at_dt": created_at_dt,
        "passing_score": passing_score,
        "updated_at_dt": updated_at_dt,
    }
    new_quizzes = models.Quizzes(**record_to_be_added)
    db.add(new_quizzes)
    db.commit()
    db.refresh(new_quizzes)
    quizzes_inserted_record = new_quizzes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_inserted_record": quizzes_inserted_record},
    }
    return res


async def put_subjects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubjectsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    language_code: str = raw_data.language_code
    icon_url: str = raw_data.icon_url
    description: str = raw_data.description
    is_active: Union[int, float] = raw_data.is_active
    created_by_admin_id: Union[int, float] = raw_data.created_by_admin_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))
    subjects_edited_record = query.first()

    if subjects_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "icon_url": icon_url,
            "is_active": is_active,
            "description": description,
            "created_at_dt": created_at_dt,
            "language_code": language_code,
            "created_by_admin_id": created_by_admin_id,
        }.items():
            setattr(subjects_edited_record, key, value)

        db.commit()

        db.refresh(subjects_edited_record)

        subjects_edited_record = (
            subjects_edited_record.to_dict()
            if hasattr(subjects_edited_record, "to_dict")
            else vars(subjects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_edited_record": subjects_edited_record},
    }
    return res


async def delete_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subjects_deleted = record_to_delete.to_dict()
    else:
        subjects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_deleted": subjects_deleted},
    }
    return res


async def post_library_bookmarks(
    request: Request,
    db: Session,
    raw_data: schemas.PostLibraryBookmarks,
):
    user_id: Union[int, float] = raw_data.user_id
    resource_id: Union[int, float] = raw_data.resource_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "resource_id": resource_id,
        "created_at_dt": created_at_dt,
    }
    new_library_bookmarks = models.LibraryBookmarks(**record_to_be_added)
    db.add(new_library_bookmarks)
    db.commit()
    db.refresh(new_library_bookmarks)
    library_bookmarks_inserted_record = new_library_bookmarks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "library_bookmarks_inserted_record": library_bookmarks_inserted_record
        },
    }
    return res


async def put_library_bookmarks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLibraryBookmarksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    resource_id: Union[int, float] = raw_data.resource_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LibraryBookmarks)
    query = query.filter(and_(models.LibraryBookmarks.id == id))
    library_bookmarks_edited_record = query.first()

    if library_bookmarks_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "resource_id": resource_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(library_bookmarks_edited_record, key, value)

        db.commit()

        db.refresh(library_bookmarks_edited_record)

        library_bookmarks_edited_record = (
            library_bookmarks_edited_record.to_dict()
            if hasattr(library_bookmarks_edited_record, "to_dict")
            else vars(library_bookmarks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"library_bookmarks_edited_record": library_bookmarks_edited_record},
    }
    return res


async def delete_library_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LibraryBookmarks)
    query = query.filter(and_(models.LibraryBookmarks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        library_bookmarks_deleted = record_to_delete.to_dict()
    else:
        library_bookmarks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"library_bookmarks_deleted": library_bookmarks_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJuaXlvbnppbWFtdXN0YWtpbTEyQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjcyOWUzZDFkNGY2MTRmOWI4N2M0OGU0ODAyNzBhYTBjIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTQiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIk11c3Rha2ltTml5b256aW1hIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg2NzQ1ODc0LCAiZXhwaXJ5X3RpbWUiOiAxNzg2NzQ1ODc0fTJtD-_w51vHQZFj_BacIe1ZUMYnA2MoTCCYVApT6vqV81x6wYfOJLzF7_NhgHJNq_l96GBHlo5PtPBbZLhvjw4",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_e62645be8b1348e6870fc58b55e262a9",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_enrollments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEnrollmentsId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    course_id: Union[int, float] = raw_data.course_id
    progress_percent: Union[int, float] = raw_data.progress_percent
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    certificate_issued: Union[int, float] = raw_data.certificate_issued
    certificate_url: str = raw_data.certificate_url
    enrolled_at_dt: str = convert_to_datetime(raw_data.enrolled_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Enrollments)
    query = query.filter(and_(models.Enrollments.id == id))
    enrollments_edited_record = query.first()

    if enrollments_edited_record:
        for key, value in {
            "id": id,
            "course_id": course_id,
            "student_id": student_id,
            "is_completed": is_completed,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "enrolled_at_dt": enrolled_at_dt,
            "certificate_url": certificate_url,
            "completed_at_dt": completed_at_dt,
            "progress_percent": progress_percent,
            "certificate_issued": certificate_issued,
        }.items():
            setattr(enrollments_edited_record, key, value)

        db.commit()

        db.refresh(enrollments_edited_record)

        enrollments_edited_record = (
            enrollments_edited_record.to_dict()
            if hasattr(enrollments_edited_record, "to_dict")
            else vars(enrollments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"enrollments_edited_record": enrollments_edited_record},
    }
    return res


async def delete_enrollments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Enrollments)
    query = query.filter(and_(models.Enrollments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        enrollments_deleted = record_to_delete.to_dict()
    else:
        enrollments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"enrollments_deleted": enrollments_deleted},
    }
    return res


async def put_quizzes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuizzesId,
):
    id: str = raw_data.id
    course_id: Union[int, float] = raw_data.course_id
    subject_id: Union[int, float] = raw_data.subject_id
    created_by: Union[int, float] = raw_data.created_by
    title: str = raw_data.title
    passing_score: Union[int, float] = raw_data.passing_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Quizzes)
    query = query.filter(and_(models.Quizzes.id == id))
    quizzes_edited_record = query.first()

    if quizzes_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "course_id": course_id,
            "created_by": created_by,
            "subject_id": subject_id,
            "created_at_dt": created_at_dt,
            "passing_score": passing_score,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(quizzes_edited_record, key, value)

        db.commit()

        db.refresh(quizzes_edited_record)

        quizzes_edited_record = (
            quizzes_edited_record.to_dict()
            if hasattr(quizzes_edited_record, "to_dict")
            else vars(quizzes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_edited_record": quizzes_edited_record},
    }
    return res


async def delete_quizzes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quizzes)
    query = query.filter(and_(models.Quizzes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quizzes_deleted = record_to_delete.to_dict()
    else:
        quizzes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_deleted": quizzes_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """L4qG6ZeNSgTCHd249gl9eTJrjkjg9ykep0wCBoU0eX8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """L4qG6ZeNSgTCHd249gl9eTJrjkjg9ykep0wCBoU0eX8=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
