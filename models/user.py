from datetime import datetime
from pydantic import BaseModel, Field, field_validator
from bson import ObjectId

class UserCreate(BaseModel):
    username: str
    email: str
    password: str


class UserInDB(BaseModel):
    id: str = Field(..., alias="_id")
    username: str
    email: str
    hashed_password: str
    created_at: str

    @field_validator('id', mode='before')
    def convert_objectid(cls, v):
        if isinstance(v, ObjectId):
            return str(v)
        return v

    class Config:
        validate_by_name = True

class Token(BaseModel):
    access_token: str
    token_type: str