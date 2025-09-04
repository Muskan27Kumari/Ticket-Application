from bson import ObjectId
from fastapi import HTTPException, status
from datetime import datetime
from database import db
from services.auth import AuthService
from models.user import UserModel
from utils import validate_password

class UserService:
    collection = db.users

    @staticmethod
    def create_user(user_data: dict):
        if UserService.collection.find_one({"email": user_data["email"]}):
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Validate password strength
        is_valid, error_message = validate_password(user_data["password"])
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_message)
        
        user_data["password"] = AuthService.get_password_hash(user_data["password"])
        user_model = UserModel(**user_data)
        result = UserService.collection.insert_one(user_model.dict(exclude={"id"}))
        return str(result.inserted_id)

    @staticmethod
    def get_users():
        users = list(UserService.collection.find())
        for user in users:
            # Get complete profile if exists
            profile = None
            if user.get("profile_id"):
                from services.profile import ProfileService
                try:
                    profile = ProfileService.collection.find_one({"_id": ObjectId(user["profile_id"])})
                    if profile:
                        profile["id"] = str(profile["_id"])
                        del profile["_id"]
                except:
                    profile = None
            
            user["id"] = str(user["_id"])
            del user["_id"]
            user["tickets"] = [str(t) for t in user.get("tickets", [])]
            user["profile"] = profile  # Include complete profile object
        return users

    @staticmethod
    def get_user(user_id: str):
        try:
            user = UserService.collection.find_one({"_id": ObjectId(user_id)})
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            
            # Get complete profile if exists
            profile = None
            if user.get("profile_id"):
                from services.profile import ProfileService
                try:
                    profile = ProfileService.collection.find_one({"_id": ObjectId(user["profile_id"])})
                    if profile:
                        profile["id"] = str(profile["_id"])
                        del profile["_id"]
                except:
                    profile = None
            
            user["id"] = str(user["_id"])
            del user["_id"]
            user["tickets"] = [str(t) for t in user.get("tickets", [])]
            user["profile"] = profile  # Include complete profile object
            return user
        except:
            raise HTTPException(status_code=400, detail="Invalid user ID")

    @staticmethod
    def get_users_with_profiles():
        """Get all users with profile information (alias for get_users now)"""
        return UserService.get_users()

    @staticmethod
    def get_user_with_profile(user_id: str):
        """Get user with profile information (alias for get_user now)"""
        return UserService.get_user(user_id)

    @staticmethod
    def update_user(user_id: str, update_data: dict):
        try:
            if "password" in update_data:
                # Validate password strength
                is_valid, error_message = validate_password(update_data["password"])
                if not is_valid:
                    raise HTTPException(status_code=400, detail=error_message)
                update_data["password"] = AuthService.get_password_hash(update_data["password"])
            update_data["updated_at"] = datetime.utcnow()
            result = UserService.collection.update_one(
                {"_id": ObjectId(user_id)}, {"$set": update_data}
            )
            if result.matched_count == 0:
                raise HTTPException(status_code=404, detail="User not found")
            return UserService.get_user(user_id)
        except:
            raise HTTPException(status_code=400, detail="Invalid user ID")

    @staticmethod
    def delete_user(user_id: str):
        try:
            result = UserService.collection.delete_one({"_id": ObjectId(user_id)})
            if result.deleted_count == 0:
                raise HTTPException(status_code=404, detail="User not found")
        except:
            raise HTTPException(status_code=400, detail="Invalid user ID")