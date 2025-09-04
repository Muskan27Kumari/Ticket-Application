from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ProfileBase(BaseModel):
    bio: Optional[str] = None
    address: Optional[str] = None
    social_links: Optional[List[str]] = []

class ProfileCreate(ProfileBase):
    pass

class ProfileUpdate(BaseModel):
    bio: Optional[str] = None
    address: Optional[str] = None
    social_links: Optional[List[str]] = None

class ProfileOut(ProfileBase):
    id: str
    user_id: str
    image_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
