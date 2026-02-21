from pydantic import BaseModel, EmailStr, model_validator
from fastapi import HTTPException
from datetime import datetime
from typing_extensions import Self

# User
# User base class
class UserBase(BaseModel):
    email: EmailStr
    age: int
    name: str

# What we should return without any sensitive data - EXTERNAL
class UserPublic(UserBase):
    id: str
    creation: datetime
    disabled: bool

# Same as UserPublic but with Hashed Password - INTERNAL
class UserInDB(UserBase):
    id: str
    hashed_password: str
    creation: datetime
    disabled: bool
    modified: datetime | None = None

# To create a new user
class CreateUser(UserBase):
    password: str

# JWT
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

class ChangePassword(BaseModel):
    username: str
    old_password: str
    new_password: str
    password_repeat: str

    @model_validator(mode='after')
    def check_passwords_match(self) -> Self:
        if self.new_password != self.password_repeat:
            # raise ValueError('Passwords do not match')
            raise HTTPException(status_code=400, detail="Passwords do not match")
        if self.old_password == self.new_password:
            # raise ValueError('Passwords do not match')
            raise HTTPException(status_code=400, detail="Cannot use the same password")
        
        return self

# AI Response
class OpenAIResponse(BaseModel):
    id: str
    output_text: str
    model: str



# TEST
# class Token(BaseModel):
#     access_token: str
#     token_type: str

# class TokenData(BaseModel):
#     username: str | None = None

# class User(BaseModel):
#     username: str
#     email: str | None = None
#     full_name: str | None = None
#     disabled: bool | None = None


