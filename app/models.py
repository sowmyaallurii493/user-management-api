from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Literal
import re


class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    role: Literal["Admin", "User"]

    @field_validator("password")
    @classmethod
    def strong_password(cls, v):

        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"[0-9]", v):
            raise ValueError("Password must contain at least one digit")
        return v

 
#create login model
class UserLogin(BaseModel):
    email: EmailStr
    password: str

#create profile response model
class UserProfile(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str

#for update model
class UserUpdate(BaseModel):
    name: str
    email: EmailStr



