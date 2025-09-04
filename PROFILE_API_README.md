# Profile API Documentation

This document describes the Profile API endpoint that matches the exact curl function provided.

## API Endpoint

### POST `/profiles`

Creates a new profile with image upload using form data.

**URL:** `http://localhost:8000/profiles`

**Method:** `POST`

**Headers:**
- `Authorization: Bearer YOUR_TOKEN`

**Form Data:**
- `image_url` (file) - Profile image file
- `bio` (string) - User biography
- `address` (string) - User address  
- `social_links` (string) - Social media links (comma-separated or JSON array)

## Curl Example

```bash
curl --location 'http://localhost:8000/profiles' \
     --header 'Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0M0BleGFtcGxlLmNvbSIsImV4cCI6MTc1NjQ3NDI3NX0.fAc5RfRSW90wBXgRaQ3OS2lezmsQM0fIslFkqicHIFM' \
     --form 'image_url=@"/path/to/file"' \
     --form 'bio=""' \
     --form 'address=""' \
     --form 'social_links=""'
```

## PowerShell Example

```powershell
$FORM_DATA = @{
    image_url = Get-Item "C:\path\to\file"
    bio = ""
    address = ""
    social_links = ""
}

$RESPONSE = Invoke-WebRequest -Uri "http://localhost:8000/profiles" `
  -Method POST `
  -Headers @{"Authorization" = "Bearer $TOKEN"} `
  -Form $FORM_DATA
```

## Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `image_url` | File | No | Profile image file |
| `bio` | String | No | User biography |
| `address` | String | No | User address |
| `social_links` | String | No | Social media links |

## Response Format

```json
{
  "id": "string",
  "user_id": "string", 
  "image_url": "string (URL)",
  "bio": "string",
  "address": "string",
  "social_links": ["string"],
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

## Social Links Format

**Option 1: Comma-separated values**
```
https://twitter.com/username,https://linkedin.com/username,https://github.com/username
```

**Option 2: JSON array string**
```json
["https://twitter.com/username", "https://linkedin.com/username", "https://github.com/username"]
```

**Note:** Social links are stored as a list in the database, but can be provided in either format in the form data.

## Authentication

- **Required:** JWT Bearer Token
- **Header:** `Authorization: Bearer YOUR_TOKEN`
- **Token Source:** `/auth/login` or `/auth/register`

## File Upload

- **Storage:** MinIO Object Storage
- **Folder:** `profiles/`
- **URL Format:** `http://minio:9000/ticket-app/profiles/{uuid}.{extension}`
- **Auto Cleanup:** Old images deleted when updating

## Error Responses

- **400:** Profile already exists for user
- **401:** Unauthorized (missing/invalid token)
- **404:** User not found
- **500:** Server error or file upload failure

## Additional Endpoints

### GET `/profiles/me`
Get current user's profile

### GET `/profiles/{profile_id}`
Get specific profile by ID

### PUT `/profiles/{profile_id}`
Update profile with image upload

### DELETE `/profiles/{profile_id}`
Delete profile and associated image

### GET `/profiles/`
Get all profiles

## Testing

Use the provided test scripts:
- `test_profile_curl.sh` (Linux/Mac)
- `test_profile_powershell.ps1` (Windows)

## API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.

## Database Schema

```json
{
  "_id": "ObjectId",
  "user_id": "string",
  "image_url": "string",
  "bio": "string", 
  "address": "string",
  "social_links": ["string"],
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

## MinIO Integration

- **Endpoint:** `http://minio:9000`
- **Console:** `http://localhost:9001`
- **Bucket:** `ticket-app`
- **Folder:** `profiles/`
