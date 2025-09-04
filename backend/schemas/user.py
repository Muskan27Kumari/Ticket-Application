from pydantic import BaseModel, EmailStr, validator
from bson import ObjectId
from typing import List, Optional, Dict, Any
from datetime import datetime
from utils import validate_password, validate_phone

class UserBase(BaseModel):
    name: str
    email: EmailStr
    phone: str

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str
    
    @validator('password')
    def validate_password_strength(cls, v):
        is_valid, error_message = validate_password(v)
        if not is_valid:
            raise ValueError(error_message)
        return v
    
    @validator('phone')
    def validate_phone_number(cls, v):
        is_valid, error_message = validate_phone(v)
        if not is_valid:
            raise ValueError(error_message)
        return v

class UserCreate(UserBase):
    password: str
    
    @validator('password')
    def validate_password_strength(cls, v):
        is_valid, error_message = validate_password(v)
        if not is_valid:
            raise ValueError(error_message)
        return v
    
    @validator('phone')
    def validate_phone_number(cls, v):
        is_valid, error_message = validate_phone(v)
        if not is_valid:
            raise ValueError(error_message)
        return v

class UserUpdate(UserBase):
    name: str | None = None
    phone: str | None = None
    password: str | None = None
    
    @validator('password')
    def validate_password_strength(cls, v):
        if v is not None:  # Only validate if password is provided
            is_valid, error_message = validate_password(v)
            if not is_valid:
                raise ValueError(error_message)
        return v
    
    @validator('phone')
    def validate_phone_number(cls, v):
        if v is not None:  # Only validate if phone is provided
            is_valid, error_message = validate_phone(v)
            if not is_valid:
                raise ValueError(error_message)
        return v

class UserOut(UserBase):
    id: str
    created_at: datetime
    updated_at: datetime
    tickets: List[str] = []  # Ticket IDs as strings
    profile: Optional[Dict[str, Any]] = None  # Complete profile object

    class Config:
        from_attributes = True
        json_encoders = {ObjectId: str}