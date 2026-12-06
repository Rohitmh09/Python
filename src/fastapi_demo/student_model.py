from pydantic import BaseModel,EmailStr,Field,field_validator,computed_field
import json
from pathlib import Path

json_path = Path(__file__).resolve().parent.parent/ 'data' / 'student.json'

# the pydantic needed for validate the fields because normal Disctionary data types can accept any value

# {
#     "name":"", #wrong
#     "age":34,
#     "email":"this is my mail" #wrong
# }


class ValidStudent(BaseModel): #BaseModel varifies the data type and Inputs are correct or not
    name: str= Field(...,min_length=3, max_length=100,description="Enter Full Name")
    age: int = Field(ge=0,le=100,default=23,description="Enter your age")
    email: EmailStr
    course:str |None = None
    
    @field_validator('name')
    @classmethod
    def validateName(cls,value): #cls =  class model class, value = actual name value
        
        if not value.replace(" ","").isalpha():
            raise ValueError('name must contains all characters')
       
        # value.title()  converts the first character  to uppercase and the remaining characters to lowercase.
        return value.title()

    #A computed field is a field whose value is automatically calculated using other fields of the model, rather than being directly provided by the user.
    #@property calculates the value when accessed. @computed_field makes Pydantic include that value when converting the model into a dictionary or JSON.
    @computed_field
    @property
    def age_group(self)->str: #whenever we define computed_field we need to define its return type -> type
        if self.age>=18:
            return "Adult"
        else:
            return "Child"
        
             



# EXPLANATION: 
# @field_validator("name") tells Pydantic which field to validate.
# @classmethod makes the validator receive the model class as its first argument.
# cls represents the model class.
# value represents the actual value received for validation.


# s1 = ValidStudent(name="Ram",age='24',email="ram@gmail.com")
s2 = ValidStudent(name="RamEsh kumar",email="ram@gmail.com",age=12) #Show error of:Input should be a valid integer, 
# print(s2)
# print(s2.model_dump()) #convert output into dictionary (object -> Disctionary)
# print(s2.model_dump_json()) #convert output into json


with open(json_path,'r') as file:
    row = json.load(file)
# print(row)

for info in row:
    student = ValidStudent(**info) #convert data into key = value format
    # print(f'{student.name} == {student.email} == {student.age} == {student.age_group}')