from bson import ObjectId
from pydantic import BaseModel
from datetime import datetime
from typing import List

class ProfileModel(BaseModel):
    id: str | None = None
    user_id: str  # Reference to user
    image_url: str | None = None  # URL to the uploaded image
    bio: str | None = None
    address: str | None = None
    social_links: List[str] = []  # List of social media links
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()
