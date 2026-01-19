from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from starlette.status import HTTP_404_NOT_FOUND

from ..database import get_db
from .. import schemas, crud, models
from ..auth import get_current_user

router = APIRouter(prefix="/comments", tags=["Comments"])


@router.post(
    "/", response_model=schemas.CommentResponse, status_code=status.HTTP_201_CREATED
)
def create_comment(
    comment: schemas.CommentCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Create a new comment on a post

    - **content**: Comment text (1-500 characters)
    - **post_id**: ID of the post tp comment on
    """

    # Check if post exists
    post = crud.get_post_by_id(db, comment.post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    # Create comment
    db_comment = crud.create_comment(db, comment, current_user.id)

    return db_comment


@router.get("/post/{post_id}", response_model=List[schemas.CommentResponse])
def get_comments_for_post(
    post_id: int,
    skip: int = 0,
    limit: int = 50,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get all comments for a specific post

    - **post_id**: ID of the post
    - **skip**: Number of comments to skip (pagination)
    - **limit**: Maximum number of comments to return (max 100)
    """

    # Check if post exists
    post = crud.get_post_by_id(db, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    if limit > 100:
        limit = 100

    comments = crud.get_comments_by_post(db, post_id, skip, limit)

    return comments


@router.get("/{comment_id}", response_model=schemas.CommentResponse)
def get_comment(
    comment_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a single comment by ID"""
    db_comment = crud.get_comment_by_id(db, comment_id)

    if not db_comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found"
        )

    return db_comment


@router.patch("/{comment_id}", response_model=schemas.CommentResponse)
def update_comment(
    comment_id: int,
    comment_update: schemas.CommentUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update a comment (only owner can update)

    - **content**: New comment text
    """
    db_comment = crud.get_comment_by_id(db, comment_id)

    if not db_comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found"
        )

    # check ownership
    if db_comment.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own comments",
        )

    update_comment = crud.update_comment(db, comment_id, comment_update)

    return update_comment


router.delete("/{comment_id}", response_model=schemas.MessageResponse)


def delete_comment(
    comment_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Delete a comment

    Can be deleted by:
    - Comment owner
    - Post owner (moderating their post)
    """
    db_comment = crud.get_comment_by_id(db, comment_id)

    if not db_comment:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Comment not found")

    # check if user id comment owner OR post owner
    post = crud.get_post_by_id(db, db_comment.post_id)
    is_comment_owner = db_comment.user_id == current_user.id
    is_post_owner = post.user_id == current_user.id

    if not (is_comment_owner or is_post_owner):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own comment or comments on your posts",
        )

    crud.delete_comment(db, comment_id)

    return {
        "message": "Comment deleted successfully,",
        "detail": "Comment has been removed.",
    }
