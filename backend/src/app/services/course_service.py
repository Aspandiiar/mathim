
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.course import Course
from app.schemas.course import CourseCreate, CourseUpdate


def get_all_courses(db: Session):
    statement = select(Course)
    return db.scalars(statement).all()


def get_course(db: Session, course_id: int):
    course = db.get(Course, course_id)

    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    return course


def create_course(db: Session, course_data: CourseCreate):
    existing_course = db.scalar(
        select(Course).where(Course.title == course_data.title)
    )

    if existing_course:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Course with this title already exists",
        )

    new_course = Course(**course_data.model_dump())

    try:
        db.add(new_course)
        db.commit()
        db.refresh(new_course)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Course with this title already exists",
        )

    return new_course


def update_course(
    db: Session,
    course_id: int,
    updates: CourseUpdate,
):
    course = get_course(db, course_id)

    update_data = updates.model_dump(exclude_unset=True)

    if "title" in update_data:
        existing_course = db.scalar(
            select(Course).where(
                Course.title == update_data["title"],
                Course.id != course_id,
            )
        )

        if existing_course:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Course with this title already exists",
            )

    for field, value in update_data.items():
        setattr(course, field, value)

    try:
        db.commit()
        db.refresh(course)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not update course",
        )

    return course


def delete_course(db: Session, course_id: int):
    course = get_course(db, course_id)

    db.delete(course)
    db.commit()
