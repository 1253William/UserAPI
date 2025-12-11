from typing import Optional, List
from uuid import uuid4, UUID

from fastapi import FastAPI, Request, Depends, Body
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, EmailStr
from starlette import status

app = FastAPI(title="UserAPI: A light-weight in-memory User DataCRUD", version="1.0.0")

#Pydantic Models
class User(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, example="johndoe54")
    email: EmailStr = Field(..., example="johndoe@gmail.com")
    full_name: str = Field(..., min_length=3, max_length=50, example="John Doe")
    age: Optional[int] = Field(None, ge=0, le=100)


class UserFull(BaseModel):
    id: UUID
    username: str
    email: EmailStr
    full_name: str
    age: Optional[int] = None


class UserResponseModel(BaseModel):
    success: bool
    message: str
    data: User

class UsersResponseModel(BaseModel):
    success: bool
    message: str
    data: List[UserFull]


#In-memory DB (A dict mapping UUID -> user dict)
DB = {}

#Prepopulate
initial_id = uuid4()
DB[initial_id] = {
    "id": initial_id,
    "username": "johndoe54",
    "email": "johndoe@gmail.com",
    "full_name": "John Doe",
    "age": 28,
}

#Dependency
def get_db():
    """
       Example dependency — in a real app this would yield a DB session.
       For our in-memory example, we just return the DB dict.
       """
    return DB

#Custom Exception Handler
class UserNotFound(Exception):
    def __init__(self, user_id: UUID):
        self.user_id = user_id

@app.exception_handler(UserNotFound)
async def user_not_found_exception_handler(request: Request, exc: UserNotFound):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": "User not found"}
            )


#CRUD OPERATIONS
@app.get("/")
async def root():
    return JSONResponse(status_code=status.HTTP_200_OK, content={"hello": "world"})

"""
@route POST /api/v1/users
@desc An API endpoint for creating new users
@access Public
"""
@app.post("/api/v1/users", response_model=UserResponseModel, status_code=status.HTTP_201_CREATED)
async def create_user(payload: User=Body(...), db = Depends(get_db)):
    """Create a new user (body payload validated by Pydantic)"""
    new_id = uuid4()
    user = payload.model_dump()
    user["id"] = new_id
    db[new_id] = user
    return {
        "success": True,
        "message": "User created successfully",
        "data": user
    }


"""
@route GET /api/v1/users
@desc An API endpoint for retrieving all users
@access Public
"""
@app.get("/api/v1/users", response_model=UsersResponseModel, status_code=status.HTTP_200_OK)
async def get_all_users(db= Depends(get_db)):
    """Get all users"""
    return {
        "success": True,
        "message": "All users retrieved successfully",
        "data": list(db.values())
    }


###### Add API to Get single user by UUID (path parameter) here

###### Add API to replace (full update) user. Uses request body validation via UserCreate — all required fields must be present. Hint: Use PUT method

###### Add API for Partial update: only provided fields are changed. Hint: Use PATCH method

###### Add API to Delete a user.


###### python -m venv .venv
###### .\.venv\Scripts\activate
###### pip install -r requirements.txt
###### uvicorn src.main:app --reload


