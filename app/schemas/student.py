from typing import List

from pydantic import BaseModel, ConfigDict


class CourseBrief(BaseModel):
    id: int
    name: str
    model_config = ConfigDict(from_attributes=True)


class StudentCoursesResponse(BaseModel):
    student_id: int
    full_name: str
    courses: List[CourseBrief]
