from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import crud, models, schemas
from ..auth import get_current_user
from ..database import get_db


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/{user_id}", response_model=schemas.UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Get user by ID

    - ***user_id**: User ID to retrieve
    """
    db_user = crud.get_user_by_id(db, user_id)

    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    return db_user


@router.patch("/me", response_model=schemas.UserResponse)
def update_current_user(
    user_update: schemas.UserUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update current user's profile

    - **full_name**: Optional full name
    - **profile_image_url**: Optional profile image URL

    Note: To change password, use /auth/password/change endpoint
    """
    updated_user = crud.update_user(db, current_user.id, user_update)

    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    return updated_user


@router.delete("/me", response_model=schemas.MessageResponse)
def delete_current_user(
    current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """
    Delete current user's account

    WARNING: This action cannot be undone. All posts, comments, and likes will be deleted
    """
    delete_success = crud.delete_user(db, current_user.id)

    if not delete_success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    return {
        "message": "Account deleted successfully.",
        "detail": "Your account and all associated data have been permanently deleted",
    }
