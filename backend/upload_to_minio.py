import boto3
from botocore.client import Config
import os
import logging
from config import settings
from fastapi import HTTPException, UploadFile
import uuid
from typing import Optional

# Configure logging
logger = logging.getLogger(__name__)

class MinIOService:
    def __init__(self):
        # Use environment variables for MinIO credentials with fallback to config
        access_key = os.getenv("MINIO_ROOT_USER", settings.MINIO_ROOT_USER)
        secret_key = os.getenv("MINIO_ROOT_PASSWORD", settings.MINIO_ROOT_PASSWORD)
        
        if not access_key or not secret_key:
            raise HTTPException(status_code=500, detail="MinIO credentials not configured")
        
        try:
            self.s3 = boto3.client(
                's3',
                endpoint_url=settings.MINIO_ENDPOINT,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
                config=Config(signature_version='s3v4'),
                region_name=settings.MINIO_REGION
            )
            self.bucket = settings.MINIO_BUCKET
            
            # Test connection and create bucket if it doesn't exist
            self._ensure_bucket_exists()
            logger.info(f"MinIO service initialized successfully. Endpoint: {settings.MINIO_ENDPOINT}")
            
        except Exception as e:
            logger.error(f"Failed to initialize MinIO service: {e}")
            raise HTTPException(status_code=500, detail=f"MinIO initialization failed: {str(e)}")
    
    def _ensure_bucket_exists(self):
        """Ensure the bucket exists, create if it doesn't"""
        try:
            self.s3.head_bucket(Bucket=self.bucket)
            logger.info(f"Bucket '{self.bucket}' already exists")
        except:
            try:
                self.s3.create_bucket(Bucket=self.bucket)
                logger.info(f"Created bucket '{self.bucket}'")
            except Exception as e:
                logger.error(f"Failed to create bucket '{self.bucket}': {e}")
                raise
    
    def upload_file(self, file: UploadFile, folder: str = "tickets") -> str:
        """Upload a file to MinIO and return the file URL"""
        try:
            # Validate file
            if not file or not file.filename:
                raise HTTPException(status_code=400, detail="No file provided")
            
            # Generate unique filename
            file_extension = os.path.splitext(file.filename)[1] if file.filename else ""
            unique_filename = f"{folder}/{uuid.uuid4()}{file_extension}"
            
            # Upload file
            self.s3.upload_fileobj(
                file.file,
                self.bucket,
                unique_filename,
                ExtraArgs={'ContentType': file.content_type or 'application/octet-stream'}
            )
            
            logger.info(f"File uploaded successfully: {unique_filename}")
            
            # Generate URL
            file_url = f"{settings.MINIO_ENDPOINT}/{self.bucket}/{unique_filename}"
            return file_url
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to upload file: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")
    
    def delete_file(self, file_url: str) -> bool:
        """Delete a file from MinIO"""
        try:
            # Extract object key from URL
            object_key = file_url.replace(f"{settings.MINIO_ENDPOINT}/{self.bucket}/", "")
            self.s3.delete_object(Bucket=self.bucket, Key=object_key)
            logger.info(f"File deleted successfully: {object_key}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete file: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to delete file: {str(e)}")
    
    def get_file_url(self, object_key: str) -> str:
        """Generate a presigned URL for file access"""
        try:
            url = self.s3.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket, 'Key': object_key},
                ExpiresIn=3600  # URL expires in 1 hour
            )
            return url
        except Exception as e:
            logger.error(f"Failed to generate file URL: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to generate file URL: {str(e)}")
    
    def list_files(self, folder: str = "tickets") -> list:
        """List all files in a folder"""
        try:
            response = self.s3.list_objects_v2(Bucket=self.bucket, Prefix=folder)
            files = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    files.append({
                        'key': obj['Key'],
                        'size': obj['Size'],
                        'last_modified': obj['LastModified']
                    })
            return files
        except Exception as e:
            logger.error(f"Failed to list files: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to list files: {str(e)}")

# Global MinIO service instance
try:
    minio_service = MinIOService()
    logger.info("MinIO service initialized successfully")
except Exception as e:
    logger.warning(f"MinIO service initialization failed: {e}")
    minio_service = None