from typing import Annotated, Optional

from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import (
    SQLModel,
    Field,
    Session,
    create_engine,
    select
)

# -----------------------------------
# Database
# -----------------------------------

DATABASE_URL = "sqlite:///school.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


# -----------------------------------
# Models
# -----------------------------------

class Student(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    name: str = Field(index=True)
    age: int
    student_class: str
    fee: float
    contact: str
    email: str = Field(index=True)
    address: str


class StudentCreate(SQLModel):
    name: str
    age: int
    student_class: str
    fee: float
    contact: str
    email: str
    address: str


class StudentUpdate(SQLModel):
    name: Optional[str] = None
    age: Optional[int] = None
    student_class: Optional[str] = None
    fee: Optional[float] = None
    contact: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None


# -----------------------------------
# App
# -----------------------------------

app = FastAPI(title="School Portal API")


@app.on_event("startup")
def startup():
    SQLModel.metadata.create_all(engine)


# -----------------------------------
# Database Session
# -----------------------------------

def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


# -----------------------------------
# Home
# -----------------------------------

@app.get("/")
def home():
    return {"message": "Welcome to School Portal API"}


# -----------------------------------
# Create Student
# -----------------------------------

@app.post("/students", response_model=Student)
def create_student(student: StudentCreate, session: SessionDep):

    db_student = Student.model_validate(student)

    session.add(db_student)
    session.commit()
    session.refresh(db_student)

    return db_student


# -----------------------------------
# View All Students
# -----------------------------------

@app.get("/students", response_model=list[Student])
def get_students(session: SessionDep):

    students = session.exec(select(Student)).all()

    return students


# -----------------------------------
# Get Student by ID
# -----------------------------------

@app.get("/students/{student_id}", response_model=Student)
def get_student(student_id: int, session: SessionDep):

    student = session.get(Student, student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


# -----------------------------------
# Search Student by Name
# -----------------------------------

@app.get("/students/search/{name}", response_model=list[Student])
def search_student(name: str, session: SessionDep):

    statement = select(Student).where(Student.name.contains(name))

    students = session.exec(statement).all()

    return students


# -----------------------------------
# Update Student
# -----------------------------------

@app.put("/students/{student_id}", response_model=Student)
def update_student(
    student_id: int,
    updated: StudentUpdate,
    session: SessionDep
):

    student = session.get(Student, student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    update_data = updated.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(student, key, value)

    session.add(student)
    session.commit()
    session.refresh(student)

    return student


# -----------------------------------
# Delete Student
# -----------------------------------

@app.delete("/students/{student_id}")
def delete_student(student_id: int, session: SessionDep):

    student = session.get(Student, student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    session.delete(student)
    session.commit()

    return {
        "message": "Student deleted successfully"
    }