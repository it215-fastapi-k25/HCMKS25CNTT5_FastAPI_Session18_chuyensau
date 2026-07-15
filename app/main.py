from fastapi import FastAPI

from app.database import engine, Base
from app import models  # noqa: F401  (import để Base.metadata nhận đủ bảng)
from app.routers import enrollment

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Course Enrollment API")

app.include_router(enrollment.router)
