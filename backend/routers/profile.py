from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from dependencies import get_current_user
from services.profile import ProfileService
from schemas.profile import ProfileOut
from typing import List
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/profiles", tags=["profiles"])

@router.post("/", response_model=ProfileOut)
async def create_profile_with_image(
    image_url: UploadFile = File(None),
    bio: str = Form(""),
    address: str = Form(""),
    social_links: str = Form(""),
    current_user: dict = Depends(get_current_user)
):
    """
    Create a profile with image upload using form data
    Social links can be provided as comma-separated values
    Example: social_links="https://twitter.com/user,https://linkedin.com/user"
    """
    try:
        # Parse social links from comma-separated string
        social_links_list = []
        if social_links:
            social_links_list = [link.strip() for link in social_links.split(",") if link.strip()]
        
        return ProfileService.create_profile_with_image(
            image_file=image_url,
            bio=bio,
            address=address,
            social_links=social_links_list,
            current_user=current_user
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create profile with image: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create profile: {str(e)}")

@router.get("/me", response_model=ProfileOut)
async def get_my_profile(current_user: dict = Depends(get_current_user)):
    """Get the current user's profile"""
    return ProfileService.get_profile_by_user(current_user)

@router.get("/{profile_id}", response_model=ProfileOut)
async def get_profile(
    profile_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get a specific profile by ID"""
    try:
        from bson import ObjectId
        from database import db
        
        profile = db.profiles.find_one({"_id": ObjectId(profile_id)})
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        
        # Convert ObjectId to string
        profile["id"] = str(profile["_id"])
        del profile["_id"]
        
        return profile
        
    except Exception as e:
        logger.error(f"Failed to get profile: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get profile: {str(e)}")

@router.put("/{profile_id}", response_model=ProfileOut)
async def update_profile_with_image(
    profile_id: str,
    image_url: UploadFile = File(None),
    bio: str = Form(None),
    address: str = Form(None),
    social_links: str = Form(None),
    current_user: dict = Depends(get_current_user)
):
    """Update a profile with image upload using form data"""
    try:
        # Parse social links from comma-separated string
        social_links_list = None
        if social_links is not None:
            social_links_list = [link.strip() for link in social_links.split(",") if link.strip()]
        
        return ProfileService.update_profile_with_image(
            profile_id=profile_id,
            image_file=image_url,
            bio=bio,
            address=address,
            social_links=social_links_list,
            current_user=current_user
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update profile with image: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update profile: {str(e)}")

@router.delete("/{profile_id}")
async def delete_profile(
    profile_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a profile"""
    return ProfileService.delete_profile(profile_id, current_user)

@router.get("/", response_model=List[ProfileOut])
async def get_all_profiles(current_user: dict = Depends(get_current_user)):
    """Get all profiles"""
    return ProfileService.get_all_profiles()
