from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()


class StudentRequest(BaseModel):
    code: str = Field(..., min_length=1,
                      description="Mã học viên không được để trống")
    name: str = Field(..., min_length=1,
                      description="Tên học viên không được rỗng")
    email: str = Field(..., min_length=1, description="Email không được rỗng")
    age: int = Field(gt=0, description="Tuổi phải lớn hơn 0")


students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A",
        "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B",
        "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


@app.get("/students")
def get_students(
    keyword: Optional[str] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None
):
    filtered_students = students

    if keyword:
        keyword_lower = keyword.lower()
        filtered_students = [
            s for s in filtered_students
            if keyword_lower in s["name"].lower()
            or keyword_lower in s["code"].lower()
            or keyword_lower in s["email"].lower()
        ]

    if min_age is not None:
        filtered_students = [
            s for s in filtered_students if s["age"] >= min_age]

    if max_age is not None:
        filtered_students = [
            s for s in filtered_students if s["age"] <= max_age]

    return filtered_students


@app.get("/students/{student_id}")
def get_student_detail(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return student
    raise HTTPException(status_code=404, detail="Student not found")


@app.post("/students", status_code=201)
def create_student(student_data: StudentRequest):
    for student in students:
        if student["code"].lower() == student_data.code.lower():
            raise HTTPException(
                status_code=400, detail="Mã học viên đã tồn tại!")

    new_id = max([s["id"] for s in students]) + 1 if students else 1

    new_student = {
        "id": new_id,
        "code": student_data.code,
        "name": student_data.name,
        "email": student_data.email,
        "age": student_data.age
    }
    students.append(new_student)
    return new_student


@app.put("/students/{student_id}")
def update_student(student_id: int, student_data: StudentRequest):
    target_student = None
    for student in students:
        if student["id"] == student_id:
            target_student = student
            break

    if not target_student:
        raise HTTPException(status_code=404, detail="Student not found")

    for student in students:
        if student["id"] != student_id and student["code"].lower() == student_data.code.lower():
            raise HTTPException(
                status_code=400, detail="Mã học viên đã bị trùng với học viên khác!")

    target_student["code"] = student_data.code
    target_student["name"] = student_data.name
    target_student["email"] = student_data.email
    target_student["age"] = student_data.age

    return target_student


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    global students
    for i, student in enumerate(students):
        if student["id"] == student_id:
            deleted_student = students.pop(i)
            return {"message": "Xóa học viên thành công", "student": deleted_student}

    raise HTTPException(status_code=404, detail="Student not found")
