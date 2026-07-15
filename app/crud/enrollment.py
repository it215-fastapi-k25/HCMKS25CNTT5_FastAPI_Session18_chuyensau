from datetime import datetime

from sqlalchemy.orm import Session

from app.models import Student, Course, Enrollment


def get_student(db: Session, student_id: int) -> Student | None:
    return db.query(Student).filter(Student.id == student_id).first()


def get_course(db: Session, course_id: int) -> Course | None:
    return db.query(Course).filter(Course.id == course_id).first()


def get_enrollment(db: Session, student_id: int, course_id: int) -> Enrollment | None:
    return (
        db.query(Enrollment)
        .filter(
            Enrollment.student_id == student_id,
            Enrollment.course_id == course_id,
        )
        .first()
    )


def count_enrollments_by_course(db: Session, course_id: int) -> int:
    return (
        db.query(Enrollment)
        .filter(Enrollment.course_id == course_id)
        .count()
    )


def create_enrollment(db: Session, student_id: int, course_id: int) -> Enrollment:
    enrollment = Enrollment(
        student_id=student_id,
        course_id=course_id,
        enrolled_at=datetime.utcnow(),
    )
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)
    return enrollment


def get_courses_of_student(db: Session, student_id: int) -> list[Course]:
    return (
        db.query(Course)
        .join(Enrollment, Enrollment.course_id == Course.id)
        .filter(Enrollment.student_id == student_id)
        .all()
    )
