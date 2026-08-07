from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AiChats(BaseModel):
    user_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    message: Optional[str]=None
    is_user_message: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadAiChats(BaseModel):
    user_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    message: Optional[str]=None
    is_user_message: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Certificates(BaseModel):
    user_id: Optional[Union[int, float]]=None
    course_id: Optional[Union[int, float]]=None
    enrollment_id: Optional[Union[int, float]]=None
    certificate_url: Optional[str]=None
    issued_at_dt: Optional[Any]=None


class ReadCertificates(BaseModel):
    user_id: Optional[Union[int, float]]=None
    course_id: Optional[Union[int, float]]=None
    enrollment_id: Optional[Union[int, float]]=None
    certificate_url: Optional[str]=None
    issued_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CommunityComments(BaseModel):
    post_id: Optional[Union[int, float]]=None
    author_id: Optional[Union[int, float]]=None
    content: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCommunityComments(BaseModel):
    post_id: Optional[Union[int, float]]=None
    author_id: Optional[Union[int, float]]=None
    content: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CommunityPosts(BaseModel):
    author_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    content: Optional[str]=None
    media_url: Optional[str]=None
    likes_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCommunityPosts(BaseModel):
    author_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    content: Optional[str]=None
    media_url: Optional[str]=None
    likes_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Courses(BaseModel):
    teacher_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    education_level: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCourses(BaseModel):
    teacher_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    education_level: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Enrollments(BaseModel):
    student_id: Optional[Union[int, float]]=None
    course_id: Optional[Union[int, float]]=None
    progress_percent: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    certificate_issued: Optional[Union[int, float]]=None
    certificate_url: Optional[str]=None
    enrolled_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEnrollments(BaseModel):
    student_id: Optional[Union[int, float]]=None
    course_id: Optional[Union[int, float]]=None
    progress_percent: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    certificate_issued: Optional[Union[int, float]]=None
    certificate_url: Optional[str]=None
    enrolled_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameScores(BaseModel):
    user_id: Optional[Union[int, float]]=None
    game_type: Optional[str]=None
    score: Optional[Union[int, float]]=None
    played_at_dt: Optional[Any]=None


class ReadGameScores(BaseModel):
    user_id: Optional[Union[int, float]]=None
    game_type: Optional[str]=None
    score: Optional[Union[int, float]]=None
    played_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Lessons(BaseModel):
    course_id: Optional[Union[int, float]]=None
    title: str
    content: Optional[str]=None
    lesson_order: Optional[Union[int, float]]=None
    content_type: Optional[str]=None
    media_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLessons(BaseModel):
    course_id: Optional[Union[int, float]]=None
    title: str
    content: Optional[str]=None
    lesson_order: Optional[Union[int, float]]=None
    content_type: Optional[str]=None
    media_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LibraryBookmarks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    resource_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadLibraryBookmarks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    resource_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LibraryResources(BaseModel):
    title: str
    author: Optional[str]=None
    subject_id: Optional[Union[int, float]]=None
    education_level: Optional[str]=None
    category: Optional[str]=None
    file_url: Optional[str]=None
    thumbnail_url: Optional[str]=None
    uploaded_by: Optional[Union[int, float]]=None
    is_download_permitted: Optional[Union[int, float]]=None
    file_type: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadLibraryResources(BaseModel):
    title: str
    author: Optional[str]=None
    subject_id: Optional[Union[int, float]]=None
    education_level: Optional[str]=None
    category: Optional[str]=None
    file_url: Optional[str]=None
    thumbnail_url: Optional[str]=None
    uploaded_by: Optional[Union[int, float]]=None
    is_download_permitted: Optional[Union[int, float]]=None
    file_type: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuizAttempts(BaseModel):
    quiz_id: Optional[Union[int, float]]=None
    student_id: Optional[Union[int, float]]=None
    score: Optional[Union[int, float]]=None
    answers_payload: Optional[str]=None
    passed: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None


class ReadQuizAttempts(BaseModel):
    quiz_id: Optional[Union[int, float]]=None
    student_id: Optional[Union[int, float]]=None
    score: Optional[Union[int, float]]=None
    answers_payload: Optional[str]=None
    passed: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuizQuestions(BaseModel):
    quiz_id: Optional[Union[int, float]]=None
    question_text: Optional[str]=None
    question_type: Optional[str]=None
    options_payload: Optional[str]=None
    correct_answer: Optional[str]=None
    explanation: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadQuizQuestions(BaseModel):
    quiz_id: Optional[Union[int, float]]=None
    question_text: Optional[str]=None
    question_type: Optional[str]=None
    options_payload: Optional[str]=None
    correct_answer: Optional[str]=None
    explanation: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Quizzes(BaseModel):
    course_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    created_by: Optional[Union[int, float]]=None
    title: str
    passing_score: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadQuizzes(BaseModel):
    course_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    created_by: Optional[Union[int, float]]=None
    title: str
    passing_score: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subjects(BaseModel):
    name: str
    language_code: Optional[str]=None
    icon_url: Optional[str]=None
    description: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSubjects(BaseModel):
    name: str
    language_code: Optional[str]=None
    icon_url: Optional[str]=None
    description: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    education_level: Optional[str]=None
    preferred_language: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    is_suspended: Optional[Union[int, float]]=None
    dark_mode_enabled: Optional[Union[int, float]]=None
    bio: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    education_level: Optional[str]=None
    preferred_language: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    is_suspended: Optional[Union[int, float]]=None
    dark_mode_enabled: Optional[Union[int, float]]=None
    bio: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostEnrollments(BaseModel):
    student_id: Optional[Union[int, float]]=None
    course_id: Optional[Union[int, float]]=None
    progress_percent: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    certificate_issued: Optional[Union[int, float]]=None
    certificate_url: Optional[str]=None
    enrolled_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCourses(BaseModel):
    teacher_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    education_level: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLessons(BaseModel):
    course_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    content: Optional[str]=None
    lesson_order: Optional[Union[int, float]]=None
    content_type: Optional[str]=None
    media_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    education_level: Optional[str]=None
    preferred_language: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    is_suspended: Optional[Union[int, float]]=None
    dark_mode_enabled: Optional[Union[int, float]]=None
    bio: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    role: Optional[str]=None
    education_level: Optional[str]=None
    preferred_language: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    is_suspended: Optional[Union[int, float]]=None
    dark_mode_enabled: Optional[Union[int, float]]=None
    bio: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCoursesId(BaseModel):
    id: str = Field(..., max_length=100)
    teacher_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    education_level: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuizAttempts(BaseModel):
    quiz_id: Optional[Union[int, float]]=None
    student_id: Optional[Union[int, float]]=None
    score: Optional[Union[int, float]]=None
    answers_payload: Optional[str]=None
    passed: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLibraryResources(BaseModel):
    title: str = Field(..., max_length=255)
    author: Optional[str]=None
    subject_id: Optional[Union[int, float]]=None
    education_level: Optional[str]=None
    category: Optional[str]=None
    file_url: Optional[str]=None
    thumbnail_url: Optional[str]=None
    uploaded_by: Optional[Union[int, float]]=None
    is_download_permitted: Optional[Union[int, float]]=None
    file_type: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLibraryResourcesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    author: Optional[str]=None
    subject_id: Optional[Union[int, float]]=None
    education_level: Optional[str]=None
    category: Optional[str]=None
    file_url: Optional[str]=None
    thumbnail_url: Optional[str]=None
    uploaded_by: Optional[Union[int, float]]=None
    is_download_permitted: Optional[Union[int, float]]=None
    file_type: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLessonsId(BaseModel):
    id: str = Field(..., max_length=100)
    course_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    content: Optional[str]=None
    lesson_order: Optional[Union[int, float]]=None
    content_type: Optional[str]=None
    media_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubjects(BaseModel):
    name: str = Field(..., max_length=100)
    language_code: Optional[str]=None
    icon_url: Optional[str]=None
    description: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuizQuestions(BaseModel):
    quiz_id: Optional[Union[int, float]]=None
    question_text: Optional[str]=None
    question_type: Optional[str]=None
    options_payload: Optional[str]=None
    correct_answer: Optional[str]=None
    explanation: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuizQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    quiz_id: Optional[Union[int, float]]=None
    question_text: Optional[str]=None
    question_type: Optional[str]=None
    options_payload: Optional[str]=None
    correct_answer: Optional[str]=None
    explanation: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAiChats(BaseModel):
    user_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    message: Optional[str]=None
    is_user_message: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAiChatsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    message: Optional[str]=None
    is_user_message: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCommunityComments(BaseModel):
    post_id: Optional[Union[int, float]]=None
    author_id: Optional[Union[int, float]]=None
    content: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommunityCommentsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Optional[Union[int, float]]=None
    author_id: Optional[Union[int, float]]=None
    content: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameScores(BaseModel):
    user_id: Optional[Union[int, float]]=None
    game_type: Optional[str]=None
    score: Optional[Union[int, float]]=None
    played_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameScoresId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    game_type: Optional[str]=None
    score: Optional[Union[int, float]]=None
    played_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCommunityPosts(BaseModel):
    author_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    content: Optional[str]=None
    media_url: Optional[str]=None
    likes_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommunityPostsId(BaseModel):
    id: str = Field(..., max_length=100)
    author_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    content: Optional[str]=None
    media_url: Optional[str]=None
    likes_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCertificates(BaseModel):
    user_id: Optional[Union[int, float]]=None
    course_id: Optional[Union[int, float]]=None
    enrollment_id: Optional[Union[int, float]]=None
    certificate_url: Optional[str]=None
    issued_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCertificatesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    course_id: Optional[Union[int, float]]=None
    enrollment_id: Optional[Union[int, float]]=None
    certificate_url: Optional[str]=None
    issued_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuizAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    quiz_id: Optional[Union[int, float]]=None
    student_id: Optional[Union[int, float]]=None
    score: Optional[Union[int, float]]=None
    answers_payload: Optional[str]=None
    passed: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuizzes(BaseModel):
    course_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    created_by: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    passing_score: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    language_code: Optional[str]=None
    icon_url: Optional[str]=None
    description: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLibraryBookmarks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    resource_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLibraryBookmarksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    resource_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEnrollmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Optional[Union[int, float]]=None
    course_id: Optional[Union[int, float]]=None
    progress_percent: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    certificate_issued: Optional[Union[int, float]]=None
    certificate_url: Optional[str]=None
    enrolled_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuizzesId(BaseModel):
    id: str = Field(..., max_length=100)
    course_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    created_by: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    passing_score: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetEnrollmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_enrollments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCoursesIdQueryParams(BaseModel):
    """Query parameter validation for get_courses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLibraryResourcesIdQueryParams(BaseModel):
    """Query parameter validation for get_library_resources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuizQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_quiz_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLessonsIdQueryParams(BaseModel):
    """Query parameter validation for get_lessons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCoursesIdQueryParams(BaseModel):
    """Query parameter validation for delete_courses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuizAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_quiz_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLibraryResourcesIdQueryParams(BaseModel):
    """Query parameter validation for delete_library_resources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLessonsIdQueryParams(BaseModel):
    """Query parameter validation for delete_lessons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuizQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quiz_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAiChatsIdQueryParams(BaseModel):
    """Query parameter validation for get_ai_chats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAiChatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ai_chats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommunityCommentsIdQueryParams(BaseModel):
    """Query parameter validation for get_community_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameScoresIdQueryParams(BaseModel):
    """Query parameter validation for get_game_scores_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameScoresIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_scores_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommunityPostsIdQueryParams(BaseModel):
    """Query parameter validation for get_community_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommunityPostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_community_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommunityCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_community_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCertificatesIdQueryParams(BaseModel):
    """Query parameter validation for get_certificates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCertificatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_certificates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuizAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quiz_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuizzesIdQueryParams(BaseModel):
    """Query parameter validation for get_quizzes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLibraryBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for get_library_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLibraryBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for delete_library_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEnrollmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_enrollments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuizzesIdQueryParams(BaseModel):
    """Query parameter validation for delete_quizzes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
