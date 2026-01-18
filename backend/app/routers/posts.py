from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from ..s3 import delete_file_from_s3, upload_file_to_s3
from ..database import get_db
from ..auth import get_current_user
from .. import schemas, models, crud


router = APIRouter(prefix="/posts", tags=["Posts"])


@router.post(
    "/", response_model=schemas.PostResponse, status_code=status.HTTP_201_CREATED
)
async def create_post(
    image: UploadFile = File(...),
    caption: Optional[str] = Form(None),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Create a new post with image upload

    - **image**: Image file (JPEG, PNG, GIF, WebP - max 5MB)
    - **caption**: Optional caption text
    """

    # Upload image to S3
    image_url = upload_file_to_s3(image, folder="posts")

    # Create post in database
    post_data = schemas.PostCreate(caption=caption)
    db_post = crud.create_post(db, post_data, current_user.id, image_url)

    # Prepare response
    response = schemas.PostResponse.model_validate(db_post)
    response.likes_count = len(db_post.liked_by)
    response.comments_count = len(db_post.comments)
    response.is_liked_by_current_user = current_user in db_post.liked_by

    return response


@router.get("/", response_model=List[schemas.PostResponse])
def get_posts(
    skip: int = 0,
    limit: int = 20,
    user_id: Optional[int] = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get paginated posts feed

    - **skip**: Number of posts to skip (for pagination)
    - **limit**: Maximum number of posts to return (max 100)
    - **user_id**: Optinal - filter posts by specific user
    """
    if limit > 100:
        limit = 100

    posts = crud.get_posts(db, skip, limit, user_id)

    # Prepare response with computed fields
    response_posts = []
    for post in posts:
        post_response = schemas.PostResponse.model_validate(post)
        post_response.likes_count = len(post.liked_by)
        post_response.comments_count = len(post.comments)
        post_response.is_liked_by_current_user = current_user in post.liked_by
        response_posts.append(post_response)

    return response_posts


@router.get("/{post_id}", response_model=schemas.PostResponse)
def get_post(
    post_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a single post by ID"""
    db_post = crud.get_post_by_id(db, post_id)

    if not db_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    # Prepare response
    response = schemas.PostResponse.model_validate(db_post)
    response.likes_count = len(db_post.liked_by)
    response.comments_count = len(db_post.comments)
    response.is_liked_by_current_user = current_user.id in db_post.liked_by

    return response


@router.patch("/{post_id}", response_model=schemas.PostResponse)
def update_post(
    post_id: int,
    post_update: schemas.PostUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update post caption (only owner can update)

    - **caption**: New caption text
    """
    db_post = crud.get_post_by_id(db, post_id)

    if not db_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    # Check ownership
    if db_post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own posts",
        )

    updated_post = crud.update_post(db, post_id, post_update)

    # Prepare response
    response = schemas.PostResponse.model_validate(update_post)
    response.likes_count = len(updated_post.liked_by)
    response.comments_count = len(updated_post.comments)
    response.is_liked_by_current_user = current_user.id in updated_post.liked_by

    return response


@router.delete("/{post_id}", response_model=schemas.MessageResponse)
def delete_post(
    post_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Delete a post (only owner can delete)
    Also deletes the image from S3
    """

    db_post = crud.get_post_by_id(db, post_id)

    if not db_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    # Check ownership
    if db_post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own posts",
        )

    # Delete from S3 first (before deleting from DB)
    image_url = db_post.image_url
    delete_file_from_s3(image_url)

    # Delete from database
    crud.delete_post(db, post_id)

    return {
        "message": "Post deleted successfully.",
        "detail": "Post and associated image have been removed.",
    }


@router.post("/{post_id}/like", response_model=schemas.MessageResponse)
def like_post(
    post_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Like a post"""
    success = crud.like_post(db, post_id, current_user)

    if not success:
        # Either post not found or already liked
        db_post = crud.get_post_by_id(db, post_id)
        if not db_post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
            )
        return {"message": "Post already liked"}

    return {"message": "Post liked successfully."}


@router.delete("/{post_id}/like", response_model=schemas.MessageResponse)
def unlike_post(
    post_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Unlike a post"""
    success = crud.unlike_post(db, post_id, current_user)

    if not success:
        # Either post not found or not liked
        db_post = crud.get_post_by_id(db, post_id)
        if not db_post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
            )
        return {"message": "Post not liked"}

    return {"message": "Post unliked successfully"}
