from typing import Optional
import uuid
import boto3
from botocore.exceptions import ClientError
from fastapi import HTTPException, UploadFile, status
from .config import get_settings


settings = get_settings()

# Initialize S3 client
s3_client = boto3.client(
    "s3",
    aws_access_key_id=settings.aws_access_key_id,
    aws_secret_access_key=settings.aws_secret_access_key,
    region_name=settings.aws_region,
)


def upload_file_to_s3(file: UploadFile, folder: str = "posts") -> str:
    """
    Upload file to S3 and return the URL

    Args:
        file: FastAPI UploadFile object
        folder: S3 folder/prefix (e.g., 'posts', 'profiles')

    Returns:
        Public URL of uploaded file

    Raises:
        HTTPExceptions: If upload fails
    """

    try:
        # Validate file type
        allowed_types = [
            "image/jpeg",
            "image/jpg",
            "image/png",
            "image/gif",
            "image/webp",
        ]
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}",
            )

        # Validate file size (max 5MB)
        file.file.seek(0, 2)  # Move to end of file
        file_size = file.file.tell()  # Get position (file size)
        file.file.seek(0)  # Reset to beginning

        max_size = 5 * 1024 * 1024  # 5MB
        if file_size > max_size:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max size: {max_size / 1024 / 1024}MB",
            )

        # Generate unique filename
        file_extension = file.filename.split(".")[-1]
        unique_filename = f"{folder}/{uuid.uuid4()}.{file_extension}"

        # Upload to S3
        s3_client.upload_fileobj(
            file.file,
            settings.s3_bucket_name,
            unique_filename,
            ExtraArgs={
                "ContentType": file.content_type,
            },
        )

        # Generate URL
        file_url = f"https://{settings.s3_bucket_name}.s3.{settings.aws_region}.amazonaws.com/{unique_filename}"

        return file_url

    except ClientError as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to upload file to S3: {str(e)}"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")


def delete_file_from_s3(file_url: str) -> bool:
    """
    Delete file from S3 given its URL

    Args:
        file_url: Full S3 URL of the file

    Returns:
        True if deletion successful. False otherwise
    """

    try:
        # Extract key from URL
        # URL format: https://bucket.s3.region.amazonaws.com/folder/filename.ext
        key = file_url.split(
            f"{settings.s3_bucket_name}.s3.{settings.aws_region}.amazonaws.com/"
        )[1]

        s3_client.delete_object(Bucket=settings.s3_bucket_name, Key=key)

        return True

    except Exception as e:
        print(f"Failed to delete file from S3: {str(e)}")
        return False


def generate_presigned_url(file_key: str, expiration: int = 3600) -> Optional[str]:
    """
    Generate a presigned URL for secure file access

    Args:
        file_key: S3 object key (e.g., 'posts/uuid.jpg')
        expiration: URL validity in seconds (default: 1 hour)

    Returns:
        Presigned URL or None if generation fails
    """
    try:
        url = s3_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.s3_bucket_name, "Key": file_key},
            ExpiresIn=expiration,
        )
        return url
    except ClientError as e:
        print(f"Failed to generate presigned URL: {str(e)}")
        return None
