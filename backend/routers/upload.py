from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from dependencies import get_current_user
from upload_to_minio import minio_service
from typing import List
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/upload", tags=["file-upload"])

@router.post("/file")
async def upload_file(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Upload a file to MinIO storage"""
    try:
        if not minio_service:
            raise HTTPException(status_code=503, detail="MinIO service not available")
        
        # Upload file to MinIO
        file_url = minio_service.upload_file(file, folder="tickets")
        
        return {
            "message": "File uploaded successfully",
            "file_url": file_url,
            "filename": file.filename,
            "size": file.size,
            "content_type": file.content_type
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.post("/files")
async def upload_multiple_files(
    files: List[UploadFile] = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Upload multiple files to MinIO storage"""
    try:
        if not minio_service:
            raise HTTPException(status_code=503, detail="MinIO service not available")
        
        uploaded_files = []
        for file in files:
            file_url = minio_service.upload_file(file, folder="tickets")
            uploaded_files.append({
                "filename": file.filename,
                "file_url": file_url,
                "size": file.size,
                "content_type": file.content_type
            })
        
        return {
            "message": f"{len(uploaded_files)} files uploaded successfully",
            "files": uploaded_files
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Multiple file upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.delete("/file")
async def delete_file(
    file_url: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a file from MinIO storage"""
    try:
        if not minio_service:
            raise HTTPException(status_code=503, detail="MinIO service not available")
        
        success = minio_service.delete_file(file_url)
        return {"message": "File deleted successfully" if success else "File deletion failed"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File deletion failed: {e}")
        raise HTTPException(status_code=500, detail=f"Deletion failed: {str(e)}")

@router.get("/files")
async def list_files(
    folder: str = "tickets",
    current_user: dict = Depends(get_current_user)
):
    """List all files in a folder"""
    try:
        if not minio_service:
            raise HTTPException(status_code=503, detail="MinIO service not available")
        
        files = minio_service.list_files(folder)
        return {
            "folder": folder,
            "files": files,
            "count": len(files)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File listing failed: {e}")
        raise HTTPException(status_code=500, detail=f"Listing failed: {str(e)}")

