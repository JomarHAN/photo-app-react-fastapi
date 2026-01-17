from typing import List, Optional
from sqlalchemy.orm import Session

from .auth import get_password_hash
from . import models, schemas

# ============ USER CRUD OPERATIONS ============


def get_user_by_usename(db: Session, username: str) -> Optional[models.User]:
    """Get user by username"""
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    """Get user by email"""
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_id(db: Session, user_id: str) -> Optional[models.User]:
    """Get user by user ID"""
    return db.query(models.User).filter(models.User.id == user_id).first()


def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    """Create a new user"""
    hashed_password = get_password_hash(user.password)

    db_user = models.User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hashed_password=hashed_password,
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)  # Create the ID and created_at from database

    return db_user


def update_user(
    db: Session, user_id: int, user_update: schemas.UserUpdate
) -> Optional[models.User]:
    """Update user profile (NOT password)"""
    db_user = get_user_by_id(db, user_id)

    if not db_user:
        return None

    # Only update fields that were provided (exclude_unset=True)
    update_data = user_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_user, field, value)

    db.commit()
    db.refresh(db_user)

    return db_user


def update_user_password(db: Session, user_id: int, new_password: str) -> models.User:
    """Update user password (after verification in route)"""
    db_user = get_user_by_id(db, user_id)

    db_user.hashed_password = get_password_hash(new_password)

    db.commit()
    db.refresh(db_user)

    return db_user


def delete_user(db: Session, user_id: int) -> bool:
    """Delete user account"""
    db_user = get_user_by_id(db, user_id)

    if not db_user:
        return False

    db.delete(db_user)
    db.commit()

    return True


# ============ POST CRUD OPERATIONS (Preview) ============


def create_post(
    db: Session, post: schemas.PostCreate, user_id: int, image_url: str
) -> models.Post:
    """Create a new post"""
    db_post = models.Post(caption=post.caption, image_url=image_url, user_id=user_id)

    db.add(db_post)
    db.commit()
    db.refresh(db_post)

    return db_post


def get_posts(db: Session, skip: int = 0, limit: int = 20) -> List[models.Post]:
    """Get paginated posts"""
    return (
        db.query(models.Post)
        .order_by(models.Post.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_post_by_id(db: Session, post_id: int) -> Optional[models.Post]:
    """Get single post by ID"""
    return db.query(models.Post).filter(models.Post.id == post_id).first()
