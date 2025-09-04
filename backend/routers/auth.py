from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from bson import ObjectId
from schemas.token import Token
from schemas.user import UserRegister
from services.auth import AuthService
from dependencies import get_current_user
from services.user import UserService
from utils import validate_password

router = APIRouter()

@router.post("/register", response_model=Token)
def register(user_data: UserRegister):
    # Validate password strength
    is_valid, error_message = validate_password(user_data.password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )
    
    # Create user with all the provided data
    user_id = UserService.create_user(user_data.dict())
    user = UserService.collection.find_one({"_id": ObjectId(user_id)})
    return AuthService.create_token_for_user(user)
   
@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = AuthService.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return AuthService.create_token_for_user(user)

