from fastapi import FastAPI, Request,status, Path as Fpath, Query
import json
from pathlib import Path
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from helper.get_json_data import get_students_data, get_student
from starlette.exceptions import HTTPException
from .student_model import ValidStudent
from pydantic import BaseModel,Field,EmailStr

from fastapi.middleware.cors import CORSMiddleware #allow to access api



app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[                 #also we can wride ["*"]
        "http://localhost:8501",
        "http://127.0.0.1:8501",
    ],
    allow_credentials=True,    #pass cookies
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"], # ["*"]
    allow_headers=["Content-Type"], # ["*"]
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code= exc.status_code,
        content={'message':str(exc.detail)}
    )


# @app.exception_handler(RequestValidationError)
# async def validation_exception_handler(request:Request, exc:RequestValidationError):
#     return JSONResponse(
#         status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
#         content={"message": "Invalid input, please enter valid input."}
#     )



@app.get('/')
def getURL():
    return {'Success':200,'message':'Data fetch successfully'}

json_path =  Path(__file__).resolve().parent.parent / 'data'/ 'student.json'
@app.get('/student')
def getStudents():
    return get_students_data()


@app.get('/student/{id}')    # below Fpath we use to set indication inside the docs allow to strictly required field
                            # only visible in /docs not for url base search

                            #it is path parameter so we use Path (Fpath)
def getStudent(id:int = Fpath(...,description='id integer required', examples=[1])):
    student = get_student(id)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="user not Found.")
    return student

@app.get('/genderdata') #here gener is query parameter so we use Query as like path
                        #Instead of ... (compaulsory) we use None default value
def getGenderWiseData(gender:str = Query(None,description='Enter gender after URL',openapi_examples={ "male": {"summary": "Male", "value": "Male"}, "female":{"summary":"Female",'value':'Female'}})):
    students = get_students_data()

    if students is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='User Not Found.')
    
    if gender is None:
        return students
    
    filterData = []
    for student in students:        #casefold() converts a string to a normalized lowercase form for case-insensitive comparisons.
        if student['gender'].casefold() == gender.strip().casefold():
            filterData.append(student)
    return filterData

# -------------Sort and Order by Query parameter------------
SORT_FIELDS = ['name','age']
SORT_ORD = ['asc','desc']

@app.get('/sort')
def getSortedData(sort_by:str = Query(
                                        ...,
                                        openapi_examples={
                                            "name": {"summary": "Sort by name", "value": "name"},
                                            "age": {"summary": "Sort by age", "value": "age"},
                                        },
                                    ),
                  sort_ord:str = Query(...,openapi_examples={'asc':{'summary':'Ascending','value':'asc'},
                                                             'desc':{'summary':'Descending','value':'desc'}})):

    if sort_by not in SORT_FIELDS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Check sort by field"
        )

    if sort_ord not in SORT_ORD:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Please check sort by value: {sort_by} it is not in fields'
        )

    data = get_students_data()

    reverse = (sort_ord == 'desc')

    return sorted(data,key=lambda s:s[sort_by],reverse=reverse)
    

@app.get('/pagination')
def pagination(page:int = Query(1,ge=1,description='Enter Page No:')     #ge =(greater than equel to >=) and le = (less than equel to <=)
                ,limit:int = Query(5,ge=2,le=10)):
    data = get_students_data()

    if data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student Data Not Found."
        )

    start = (page-1)*limit
    end = start + limit
    page_wise_data = data[start:end]

    return page_wise_data


# ----Pydantic Lib Use-----
@app.post('/student',status_code=status.HTTP_201_CREATED)
def addStudent(student:ValidStudent):
    data  =  get_students_data()
    next_id = max((stu['id'] for stu in data),default = 0) +1

    new_student_data = student.model_dump() #convert model in to disctionary student.model_dump(excludes=name) it return other than name

    if any(new_student_data['email'] == stu['email'] for stu in data) : #any() returns True if at least one item in an iterable is true.
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Email Already Exixts")

    new_student_data['id'] = next_id
    data.append(new_student_data)

    with json_path.open('w',encoding='utf-8') as file:
        json.dump(data,file,indent=2)

    return {"status":status.HTTP_200_OK, "student": new_student_data, "message":"Student Added Successfully"}



class UpdateStudent(BaseModel):
    name:str | None = Field(None,min_length=3, max_length=100,description="Enter Full Name:")
    age:int | None = Field(None,ge=1,le=100,description="Enter your age") 
    email:EmailStr | None = None
    course:str |None = Field(None,min_length=3, max_length=100,description="Enter Course name:")

@app.put('/updatestudent/{id}')
def updatedtudent(student:UpdateStudent,id:int = Fpath(...,ge=1,description="Enter Student id")):
    data = get_students_data()

    is_student_exists = False
    for stu in data:
        if stu['id'] == id:
            is_student_exists = True

    if not is_student_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Student Not found")    

    updated_stu = student.model_dump(exclude_unset=True) #update only the fields the client sent
    for stu in data:
        if stu['id'] == id:
            stu.update(updated_stu) #Python’s built-in dictionary method. It doesn’t compare fields; it copies the key/value pairs from updated_stu into stu:

    with json_path.open('w',encoding='utf-8') as file:
        json.dump(data,file,indent=2)
    
    return{"status":status.HTTP_200_OK,"message":('Student Present in data').title()}


@app.delete('/student/{id}')
def deleteStudent(id:int = Fpath(...,ge=1,description="Enter Student id to delete")):
    data = get_students_data()
    student = next((student for student in data if student['id'] == id), None)

    print(student)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Student not found")

    data.remove(student)
    with json_path.open('w',encoding='utf-8') as file:
        json.dump(data,file,indent=2)

    return {'status':status.HTTP_200_OK,'message':f"Student {id} deleted successfully"}


@app.patch('/updateStudentEmail/{id}')
def updateStudentName(student:UpdateStudent,id:int = Fpath(...,ge=1,description="Enter Student id for update")):
    upd_stu = student.model_dump(exclude_unset=True) #je null asel te sodun
    print(upd_stu)
    data = get_students_data()
    is_exists = False
    for std in data:
        if std['id'] == id:
            is_exists = True

    if not is_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Student not found")

    for std in data:
        if std['id'] == id:
            std.update(upd_stu)

    with json_path.open('w',encoding='UTF-8') as file:
        json.dump(data,file,indent=2)

    return {'status':status.HTTP_200_OK,'student':student,'message':('Student name updated').title()}
    


def main():
    print('JAY SHREE RAM')


if __name__ == '__main__':
    main()