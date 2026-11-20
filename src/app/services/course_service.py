from sqlalchemy.orm import Session

from app.models.course import Course
from app.schemas.course import CourseCreate, CourseUpdate


def get_all_courses(db: Session):
    return db.query(Course).all()


def get_course(db: Session, course_id: int):
    return (
        db.query(Course)
        .filter(Course.id == course_id)
        .first()
    )


def create_course(db: Session, course_data: CourseCreate):
    new_course = Course(**course_data.model_dump())

    db.add(new_course)
    db.commit()
    db.refresh(new_course)

    return new_course


def update_course(
    db: Session,
    course: Course,
    updates: CourseUpdate,
):
    update_data = updates.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(course, field, value)

    db.commit()
    db.refresh(course)

    return course


def delete_course(db: Session, course: Course):
    db.delete(course)
    db.commit()
