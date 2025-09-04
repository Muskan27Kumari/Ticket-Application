from bson import ObjectId
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class UserModel(BaseModel):
    id: str | None = None
    name: str
    email: str
    password: str  # Hashed
    phone: str
    tickets: list[str] = []  # References to ticket IDs
    profile_id: Optional[str] = None  # Reference to profile ID
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()