from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import crud
from app.schemas.enrollment import EnrollmentCreate, EnrollmentResponse
from app.schemas.student import StudentCoursesResponse

router = APIRouter(tags=["Enrollments"])


@router.post(
    "/enrollments",
    response_model=EnrollmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_enrollment(
    data: EnrollmentCreate,
    db: Session = Depends(get_db),
):
    # 1. Sinh viên phải tồn tại
    student = crud.enrollment.get_student(db, data.student_id)
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sinh viên không tồn tại",
        )

    # 2. Khóa học phải tồn tại
    course = crud.enrollment.get_course(db, data.course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Khóa học không tồn tại",
        )

    # 3. Sinh viên phải có trạng thái ACTIVE
    if student.status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sinh viên không ở trạng thái hoạt động (ACTIVE)",
        )

    # 4. Khóa học phải có trạng thái OPEN
    if course.status != "OPEN":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Khóa học hiện không mở đăng ký",
        )

    # 5. Không được đăng ký trùng một khóa học
    if crud.enrollment.get_enrollment(db, data.student_id, data.course_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sinh viên đã đăng ký khóa học này",
        )

    # 6. Số lượng đăng ký hiện tại phải nhỏ hơn max_students
    current_count = crud.enrollment.count_enrollments_by_course(db, data.course_id)
    if current_count >= course.max_students:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Khóa học đã đủ số lượng sinh viên",
        )

    # 7. Tất cả điều kiện hợp lệ -> tạo Enrollment
    return crud.enrollment.create_enrollment(db, data.student_id, data.course_id)


@router.get(
    "/students/{student_id}/courses",
    response_model=StudentCoursesResponse,
)
def get_student_courses(
    student_id: int,
    db: Session = Depends(get_db),
):
    student = crud.enrollment.get_student(db, student_id)
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sinh viên không tồn tại",
        )

    courses = crud.enrollment.get_courses_of_student(db, student_id)

    return {
        "student_id": student.id,
        "full_name": student.full_name,
        "courses": courses,
    }
