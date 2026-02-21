import jwt
from jwt.exceptions import InvalidTokenError
from dotenv import dotenv_values
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone
from app.schemas import UserInDB, CreateUser, UserPublic, TokenData, UserBase, Token, ChangePassword

# Firebase
from app.firebase import database

# Reference doc
# https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/

# Router
router = APIRouter(
    prefix="/api/v1/auth",
    tags=["login"],
    responses={
        404: {"description": "User not found"},
        422: {"description": "Validation error"},
        401: {"description": "Unauthorized - invalid token"}
    }
)

# Constant values
env = dotenv_values(".env")
SECRET_KEY = env['SECRET_KEY']
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash(env['HASH'])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

# Auth functions
def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

def get_password_hash(password):
    return password_hash.hash(password)

# Get user from db, return UserINDB
def get_user(email: str):
    query = database.collection('users').where('email', '==', email).limit(1)
    results = query.get()

    if not results:
        return None
    
    snapshot = results[0]
    row = snapshot.to_dict()
    return UserInDB(**row)

# Compare passwords, return DB data from get_user
def authenticate_user(email: str, password: str):
    user = get_user(email)
    
    if not user:
        verify_password(password, DUMMY_HASH)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="User does not exists"
        )
    if not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Wrong credentials"
        )
    
    return user

# Create user
def create_user(new_user: CreateUser):
    user = get_user(new_user.email)

    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Email already registered"
        )
    
    new_doc_ref = database.collection('users').document()

    data = {
        'id': new_doc_ref.id,
        'age': new_user.age,
        'creation': datetime.now(timezone.utc),
        'disabled': False,
        'email': new_user.email,
        'hashed_password': get_password_hash(new_user.password),
        'name': new_user.name
    }
    
    new_doc_ref.set(data)
    return UserPublic(**data)

# Create JWT access token
def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# Get current user and return the user from db if they have proper JWT token
def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credentials_exception
    
    user = get_user(email=token_data.username)
    if user is None:
        raise credentials_exception
    return user

# Checks if user is not disabled
async def get_current_active_user(current_user: UserPublic = Depends(get_current_user)):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

# Test route, always commented
# @router.get('/test', response_model=UserPublic)
# async def test_endpoint(created_user: UserInDB = Depends(get_current_active_user)):
#     return created_user

# API routes
@router.post('/create-user', response_model=UserPublic)
async def create_user_endpoint(created_user: UserInDB = Depends(create_user)):
    return created_user

# The route here is important, this is where we get our token.
# If route here changes, oauth2_scheme also changes.
@router.post("/login", response_model=Token)
# async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
async def login_endpoint(form_data: OAuth2PasswordRequestForm = Depends()):
    # Follow the username here, but usually its the email we get.
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")

@router.get("/me", response_model=UserPublic)
async def read_users_me(current_user: UserBase = Depends(get_current_active_user)):
    return current_user

@router.post("/change-password")
async def change_password(passwords: ChangePassword, current_user: UserInDB = Depends(get_current_active_user)):
    # ChangePassword has its own validator for same password, this is the next one.
    if not verify_password(passwords.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Old password incorrect")
    
    user_ref = database.collection('users').document(current_user.id)
    try:
        update_user = user_ref.update({
            "hashed_password": get_password_hash(passwords.new_password),
            "modified": datetime.now(timezone.utc),
        })

        return {
            "status": "success",
            "message": "Password updated successfully",
            "updated_at": update_user.update_time
        }
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Failed to update database")