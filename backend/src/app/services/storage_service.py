from pathlib import Path

import boto3
from botocore.config import Config

from app.core.config import settings


class StorageService:
    def __init__(self, *, signing: bool = False):
        self.bucket = settings.s3_bucket

        self.client = boto3.client(
            "s3",
            endpoint_url=(settings.s3_public_endpoint_url if signing else None) or settings.s3_endpoint_url,
            region_name=settings.s3_region,
            aws_access_key_id=settings.s3_access_key_id,
            aws_secret_access_key=settings.s3_secret_access_key,
            config=Config(
                signature_version="s3v4",
                s3={"addressing_style": "path"},
            ),
        )

    def upload_video(
        self,
        file_path: Path,
        object_key: str,
    ) -> str:
        self.client.upload_file(
            Filename=str(file_path),
            Bucket=self.bucket,
            Key=object_key,
            ExtraArgs={
                "ContentType": "video/mp4",
            },
        )

        return object_key

    def generate_presigned_url(
        self,
        object_key: str,
        expires_in: int = 3600,
    ) -> str:
        return self.client.generate_presigned_url(
            ClientMethod="get_object",
            Params={
                "Bucket": self.bucket,
                "Key": object_key,
            },
            ExpiresIn=expires_in,
        )

    def delete_video(self, object_key: str) -> None:
        self.client.delete_object(
            Bucket=self.bucket,
            Key=object_key,
        )