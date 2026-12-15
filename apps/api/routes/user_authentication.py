# app/schemas/user.py
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional

class UserBase(BaseModel):
    email: EmailStr = Field(..., max_length=255)
    role: str = Field(..., max_length=50)

    model_config = ConfigDict(from_attributes=True)


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserRead(UserBase):
    id: int


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    role: Optional[str] = None
    password: Optional[str] = None

    model_config = ConfigDict(extra="forbid")


# app/dependencies/auth.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    if credentials is None or not credentials.scheme.lower() == "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )
    token = credentials.credentials
    # TODO: Verify JWT token and retrieve user info
    # For now, raise not implemented
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Token verification not implemented",
    )


# app/routers/user_auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List

from ..schemas.user import UserCreate, UserRead, UserUpdate
from ..dependencies.auth import get_current_user

router = APIRouter(
    prefix="/user-authentication",
    tags=["User Authentication"],
    dependencies=[Depends(get_current_user)],
    responses={401: {"description": "Unauthorized"}},
)


# Placeholder for DB session dependency
def get_db():
    # TODO: Replace with actual DB session (e.g., SQLAlchemy, Prisma, etc.)
    raise NotImplementedError("Database session dependency not implemented")


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    db=Depends(get_db)
):
    """
    Create a new user.
    """
    # TODO: Hash password, insert into DB, return created user
    raise HTTPException(status_code=501, detail="Create user not implemented")


@router.get("/", response_model=List[UserRead])
async def list_users(
    db=Depends(get_db)
):
    """
    Retrieve a list of all users.
    """
    # TODO: Query DB for users
    raise HTTPException(status_code=501, detail="List users not implemented")


@router.get("/{user_id}", response_model=UserRead)
async def get_user(
    user_id: int,
    db=Depends(get_db)
):
    """
    Retrieve a single user by ID.
    """
    # TODO: Query DB for user by ID
    raise HTTPException(status_code=501, detail="Get user not implemented")


@router.put("/{user_id}", response_model=UserRead)
async def update_user(
    user_id: int,
    payload: UserUpdate,
    db=Depends(get_db)
):
    """
    Update an existing user.
    """
    # TODO: Apply updates, hash password if provided, return updated user
    raise HTTPException(status_code=501, detail="Update user not implemented")


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    db=Depends(get_db)
):
    """
    Delete a user.
    """
    # TODO: Delete user from DB
    raise HTTPException(status_code=501, detail="Delete user not implemented")


# app/main.py
from fastapi import FastAPI
from .routers import user_auth

app = FastAPI(title="TeamPulse Platform API")

app.include_router(user_auth.router)