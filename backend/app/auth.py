from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, status
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from .database import get_db
from .config import get_settings
from .schemas import TokenData
from . import models

settings = get_settings()

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme for token extraction
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


# ============= PASSWORD HASHING ===============


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a hashed password"""
    # Truncate to 72 bytes for bcrypt
    if len(plain_password.encode("utf-8")) > 72:
        plain_password = plain_password[:72]
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a plain password"""
    # Truncate to 72 bytes for bcrypt
    if len(password.encode("utf-8")) > 72:
        password = password[:72]
    return pwd_context.hash(password)


# ============= JWT TOKEN FUNCTIONS ===============


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token

    Args:
        data: Dictionary with claims to encode (usually {"sub": username})
        expires_delta: Optional custom expiration time

    Returns"
        Encoded JWT token string
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        )

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.algorithm
    )

    return encoded_jwt


def verify_token(token: str, credentials_exception: HTTPException) -> TokenData:
    """
    Verify and decode a JWT token

    Args:
        token: JWT token string
        credentials_exception: Exception to raise if verification fails

    Returns:
        TokenData with username
    """
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        username: str = payload.get("sub")

        if username is None:
            raise credentials_exception

        token_data = TokenData(username=username)
        return token_data
    except JWTError:
        raise credentials_exception


# ============= USER AUTHENTOCATION ===============
def authenticate_user(
    db: Session, username: str, password: str
) -> Optional[models.User]:
    """
    Authenticate a user by username and password

    Returns:
        User object if authentication successful, None otherwise
    """
    user = db.query(models.User).filter(models.User.username == username).first()

    if not user:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    return user


# ============ DEPENDENCY FOR PROTECTED ROUTES ============


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> models.User:
    """
    Dependency to get the current authenticated user from JWT token

    Usage in routes:
        @router.get("/me")
        def get_me(current_user: User = Depends(get_current_user)):
            return current_user
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token_data = verify_token(token, credentials_exception)

    user = (
        db.query(models.User)
        .filter(models.User.username == token_data.username)
        .first()
    )

    if user is None:
        raise credentials_exception

    return user


def get_current_activate_user(
    current_user: models.User = Depends(get_current_user),
) -> models.User:
    """
    Optional: Add user status checking (active/inactive/banned)
    For now, just returns the current user
    """
    # Future: Check if user.is_active == True
    # if not current_user.is_active:
    #     raise HTTPException(status_code=400, detail="Inactive user")
    return current_user
