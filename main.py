from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import engine, Base, get_db
from models import Student
from schemas import StudentCreate, StudentResponse

app = FastAPI(title="Student CRUD API")

# Create table automatically
Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {"message": "FastAPI MySQL CRUD is running"}


# CREATE
@app.post("/students/", response_model=StudentResponse)
def create_student(data: StudentCreate, db: Session = Depends(get_db)):

    student = Student(
        name=data.name,
        email=data.email,
        age=data.age
    )

    db.add(student)
    db.commit()
    db.refresh(student)

    return student


# READ ALL
@app.get("/students/", response_model=list[StudentResponse])
def get_students(db: Session = Depends(get_db)):

    return db.query(Student).all()


# READ ONE
@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    return student


# UPDATE
@app.put("/students/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    data: StudentCreate,
    db: Session = Depends(get_db)
):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = data.name
    student.email = data.email
    student.age = data.age

    db.commit()
    db.refresh(student)

    return student


# DELETE
@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()

    return {"message": "Student deleted successfully"}