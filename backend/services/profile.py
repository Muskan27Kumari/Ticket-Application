from bson import ObjectId
from fastapi import HTTPException
from datetime import datetime
from typing import List
from database import db
from models.profile import ProfileModel
from upload_to_minio import minio_service
import logging

logger = logging.getLogger(__name__)

class ProfileService:
    collection = db.profiles
    user_collection = db.users

    @staticmethod
    def create_profile_with_image(image_file, bio: str = "", address: str = "", social_links: List[str] = None, current_user: dict = None):
        """Create a new profile with image upload using form data"""
        try:
            # Get user_id from current_user (it's already converted to string)
            user_id = current_user.get("id")
            if not user_id:
                raise HTTPException(status_code=400, detail="User ID not found in current user")
            
            # Check if profile already exists
            existing_profile = ProfileService.collection.find_one({"user_id": user_id})
            if existing_profile:
                raise HTTPException(status_code=400, detail="Profile already exists for this user")
            
            # Upload image to MinIO
            image_url = None
            if image_file and minio_service:
                try:
                    image_url = minio_service.upload_file(image_file, folder="profiles")
                    logger.info(f"Profile image uploaded: {image_url}")
                except Exception as e:
                    logger.error(f"Failed to upload image: {e}")
                    raise HTTPException(status_code=500, detail=f"Failed to upload image: {str(e)}")
            
            # Prepare profile data
            db_profile_data = {
                "user_id": user_id,
                "image_url": image_url,
                "bio": bio,
                "address": address,
                "social_links": social_links if social_links else [],
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            # Insert profile
            result = ProfileService.collection.insert_one(db_profile_data)
            profile_id = str(result.inserted_id)
            logger.info(f"Profile created successfully for user: {user_id}")
            
            # Update user with profile_id reference
            ProfileService.user_collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": {"profile_id": profile_id}}
            )
            logger.info(f"User updated with profile_id: {profile_id}")
            
            # Return the created profile
            created_profile = ProfileService.collection.find_one({"_id": result.inserted_id})
            created_profile["id"] = str(created_profile["_id"])
            del created_profile["_id"]
            
            return created_profile
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to create profile: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to create profile: {str(e)}")

    @staticmethod
    def get_profile_by_user(current_user: dict):
        """Get profile for the current user"""
        try:
            user_id = current_user.get("id")
            if not user_id:
                raise HTTPException(status_code=400, detail="User ID not found in current user")
            
            profile = ProfileService.collection.find_one({"user_id": user_id})
            if not profile:
                raise HTTPException(status_code=404, detail="Profile not found")
            
            # Convert ObjectId to string
            profile["id"] = str(profile["_id"])
            del profile["_id"]
            
            return profile
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to get user profile: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to get user profile: {str(e)}")

    @staticmethod
    def update_profile_with_image(profile_id: str, image_file=None, bio: str = None, address: str = None, social_links: List[str] = None, current_user: dict = None):
        """Update a profile with image upload"""
        try:
            # Verify profile exists and user owns it
            profile = ProfileService.collection.find_one({"_id": ObjectId(profile_id)})
            if not profile:
                raise HTTPException(status_code=404, detail="Profile not found")
            
            user_id = current_user.get("id")
            if profile["user_id"] != user_id:
                raise HTTPException(status_code=403, detail="Not authorized to access this profile")
            
            # Prepare update data
            update_data = {"updated_at": datetime.utcnow()}
            
            if bio is not None:
                update_data["bio"] = bio
            if address is not None:
                update_data["address"] = address
            if social_links is not None:
                update_data["social_links"] = social_links
            
            # Upload new image if provided
            if image_file and minio_service:
                try:
                    # Delete old image if exists
                    if profile.get("image_url"):
                        try:
                            minio_service.delete_file(profile["image_url"])
                            logger.info(f"Old profile image deleted: {profile['image_url']}")
                        except Exception as e:
                            logger.warning(f"Failed to delete old profile image: {e}")
                    
                    # Upload new image
                    image_url = minio_service.upload_file(image_file, folder="profiles")
                    update_data["image_url"] = image_url
                    logger.info(f"New profile image uploaded: {image_url}")
                except Exception as e:
                    logger.error(f"Failed to upload new image: {e}")
                    raise HTTPException(status_code=500, detail=f"Failed to upload image: {str(e)}")
            
            # Update profile
            result = ProfileService.collection.update_one(
                {"_id": ObjectId(profile_id)}, 
                {"$set": update_data}
            )
            
            if result.matched_count == 0:
                raise HTTPException(status_code=404, detail="Profile not found")
            
            logger.info(f"Profile updated successfully: {profile_id}")
            
            # Return updated profile
            updated_profile = ProfileService.collection.find_one({"_id": ObjectId(profile_id)})
            updated_profile["id"] = str(updated_profile["_id"])
            del updated_profile["_id"]
            
            return updated_profile
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to update profile: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to update profile: {str(e)}")

    @staticmethod
    def delete_profile(profile_id: str, current_user: dict):
        """Delete a profile"""
        try:
            # Verify profile exists and user owns it
            profile = ProfileService.collection.find_one({"_id": ObjectId(profile_id)})
            if not profile:
                raise HTTPException(status_code=404, detail="Profile not found")
            
            user_id = current_user.get("id")
            if profile["user_id"] != user_id:
                raise HTTPException(status_code=403, detail="Not authorized to access this profile")
            
            # Delete associated image if exists
            if profile.get("image_url") and minio_service:
                try:
                    minio_service.delete_file(profile["image_url"])
                    logger.info(f"Profile image deleted: {profile['image_url']}")
                except Exception as e:
                    logger.warning(f"Failed to delete profile image: {e}")
            
            # Remove profile_id reference from user
            ProfileService.user_collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$unset": {"profile_id": ""}}
            )
            logger.info(f"Profile_id reference removed from user: {user_id}")
            
            # Delete profile
            result = ProfileService.collection.delete_one({"_id": ObjectId(profile_id)})
            
            if result.deleted_count == 0:
                raise HTTPException(status_code=404, detail="Profile not found")
            
            logger.info(f"Profile deleted successfully: {profile_id}")
            return {"message": "Profile deleted successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to delete profile: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to delete profile: {str(e)}")

    @staticmethod
    def get_all_profiles():
        """Get all profiles"""
        try:
            profiles = list(ProfileService.collection.find())
            
            # Convert ObjectId to string for each profile
            for profile in profiles:
                profile["id"] = str(profile["_id"])
                del profile["_id"]
            
            return profiles
            
        except Exception as e:
            logger.error(f"Failed to get all profiles: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to get profiles: {str(e)}")
