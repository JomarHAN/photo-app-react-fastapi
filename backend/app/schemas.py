from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


# ============= USER SCHEMAS ===============
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)


class UserLogin(BaseModel):
    username: str
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, max_length=100)
    profile_image_url: Optional[str] = None


class UserResponse(UserBase):
    id: int
    profile_image_url: Optional[str] = None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class UserWithStats(UserResponse):
    post_count: int = 0
    follower_count: int = 0  # For future feature


# ============= PASSWORD MANAGEMENT SCHEMAS ===============
class PasswordUpdate(BaseModel):
    """Change password (requires current password)"""

    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=100)
    confirm_password: str = Field(..., min_length=8, max_length=100)

    @field_validator("new_password")
    @classmethod
    def password_strength(cls, v):
        """Enforce password complexity requirements"""
        if not any(char.isdigit() for char in v):
            raise ValueError("password must contain at least one digit")
        if not any(char.isupper() for char in v):
            raise ValueError("password must contain at least one uppercase letter.")
        if not any(char.islower for char in v):
            raise ValueError("password must contain at leat one lowercase letter")
        return v

    @field_validator("confirm_password")
    @classmethod
    def password_match(cls, v, info):
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("password do not match")
        return v


class PasswordReset(BaseModel):
    """Reset password reset email"""

    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Confirm password reset with token from email"""

    token: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=100)
    confirm_password: str = Field(..., min_length=8, max_length=100)

    @field_validator("confirm_password")
    @classmethod
    def password_match(cls, v, info):
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("password do not match")
        return v


# ============= POST SCHEMAS ===============


class PostBase(BaseModel):
    caption: Optional[str] = Field(None, max_length=2200)


class PostCreate(PostBase):
    pass  # image will be uploaded separately via multipart/form-data


class PostUpdate(PostBase):
    caption: Optional[str] = Field(None, max_length=2200)


class PostResponse(PostBase):
    id: int
    image_url: str
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    # Nested user info
    author: UserResponse

    # Counts (computed dynamically)
    likes_count: int = 0
    comments_count: int = 0
    is_liked_by_current_user: bool = False

    model_config = ConfigDict(from_attributes=True)


# ============= COMMENT SCHEMAS ===============


class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)


class CommentCreate(CommentBase):
    post_id: int


class CommentUpdate(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)


class CommentResponse(CommentBase):
    id: int
    user_id: int
    post_id: int
    created_at: datetime

    # Nested user info
    author: UserResponse

    model_config = ConfigDict(from_attributes=True)


# ============= AUTHENTICATION SCHEMAS ===============


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None


# ============= GENERIC RESPONSE SCHEMAS ===============
class MessageResponse(BaseModel):
    message: str
    detail: Optional[str] = None


class PaginatedResponse(BaseModel):
    items: List[PostResponse]
    total: int
    page: int
    page_size: int
    has_next: bool
