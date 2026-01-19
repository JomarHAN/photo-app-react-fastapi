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


def get_posts(
    db: Session, skip: int = 0, limit: int = 20, user_id: Optional[int] = None
) -> List[models.Post]:
    """Get paginated posts, optionally filtered by user"""
    query = db.query(models.Post)

    if user_id:
        query = query.filter(models.Post.user_id == user_id)

    return query.order_by(models.Post.created_at.desc()).offset(skip).limit(limit).all()


def get_post_by_id(db: Session, post_id: int) -> Optional[models.Post]:
    """Get single post by ID"""
    return db.query(models.Post).filter(models.Post.id == post_id).first()


def update_post(
    db: Session, post_id: int, post_update: schemas.PostUpdate
) -> Optional[models.Post]:
    """Update post caption"""
    db_post = get_post_by_id(db, post_id)

    if not db_post:
        return None

    update_data = post_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_post, field, value)

    db.commit()
    db.refresh(db_post)

    return db_post


def delete_post(db: Session, post_id: int) -> Optional[models.Post]:
    """Delete a post and return it (for S3 cleanup)"""
    db_post = get_post_by_id(db, post_id)

    if not db_post:
        return None

    db.delete(db_post)
    db.commit()

    return db_post


def get_posts_count(db: Session) -> int:
    """Get total number of posts"""
    return db.query(models.Post).count()


def like_post(db: Session, post_id: int, user: models.User) -> bool:
    """Like a post (return True if liked, False if already liked)"""
    post = get_post_by_id(db, post_id)

    if not post:
        return False

    # Check if already liked
    if user in post.liked_by:
        return False

    post.liked_by.append(user)
    db.commit()

    return True


def unlike_post(db: Session, post_id: int, user: models.User) -> bool:
    """Unlike a post (return True if unliked, False if not liked)"""
    post = get_post_by_id(db, post_id)

    if not post:
        return False

    # Check if liked
    if user in post.liked_by:
        return False

    post.liked_by.remove(user)
    db.commit()

    return True


# ============ COMMENTS CRUD OPERATIONS ============


def create_comment(
    db: Session, comment: schemas.CommentCreate, user_id: int
) -> models.Comment:
    """Create a new comment on a post"""
    db_comment = models.Comment(
        content=comment.content, post_id=comment.post_id, user_id=user_id
    )

    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)

    return db_comment


def get_comments_by_post(
    db: Session, post_id: int, skip: int = 0, limit: int = 50
) -> List[models.Comment]:
    """Get comments for a specific post"""
    return (
        db.query(models.Comment)
        .filter(models.Comment.post_id == post_id)
        .order_by(models.Comment.created_at.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_comment_by_id(db: Session, comment_id: int) -> Optional[models.Comment]:
    """Get a single comment by ID"""
    return db.query(models.Comment).filter(models.Comment.id == comment_id).first()


def update_comment(
    db: Session, comment_id: int, comment_update: schemas.CommentUpdate
) -> Optional[models.Comment]:
    """Update a comment"""
    db_comment = get_comment_by_id(db, comment_id)

    if not db_comment:
        return None

    update_data = comment_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_comment, field, value)

    db.commit()
    db.refresh(db_comment)

    return db_comment


def delete_comment(db: Session, comment_id: int) -> bool:
    """Delete a comment"""
    db_comment = get_comment_by_id(comment_id)

    if not db_comment:
        return False

    db.delete(db_comment)
    db.commit()

    return True


def get_comments_count_by_post(db: Session, post_id: int) -> int:
    """Get total number of comments for a post"""
    return db.query(models.Comment).filter(models.Comment.post_id == post_id).count()
