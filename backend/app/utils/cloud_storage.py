import os
import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional
from app.core.config import settings


class CloudStorage(ABC):
    @abstractmethod
    async def upload_file(self, file_content: bytes, filename: str, folder: str = "uploads") -> str:
        pass

    @abstractmethod
    async def delete_file(self, file_url: str) -> bool:
        pass

    @abstractmethod
    def get_public_url(self, file_key: str) -> str:
        pass


class LocalStorage(CloudStorage):
    def __init__(self):
        self.upload_dir = settings.UPLOAD_DIR
        os.makedirs(self.upload_dir, exist_ok=True)

    def _generate_filename(self, original_filename: str, folder: str) -> str:
        ext = os.path.splitext(original_filename)[1] or ".jpg"
        unique_name = f"{datetime.now().strftime('%Y%m%d')}_{uuid.uuid4().hex[:8]}{ext}"
        return os.path.join(folder, unique_name)

    async def upload_file(self, file_content: bytes, filename: str, folder: str = "uploads") -> str:
        relative_path = self._generate_filename(filename, folder)
        full_path = os.path.join(self.upload_dir, relative_path)
        
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        
        with open(full_path, "wb") as f:
            f.write(file_content)
        
        return f"/{self.upload_dir}/{relative_path}"

    async def delete_file(self, file_url: str) -> bool:
        try:
            if file_url.startswith(f"/{self.upload_dir}/"):
                relative_path = file_url[len(f"/{self.upload_dir}/"):]
                full_path = os.path.join(self.upload_dir, relative_path)
                if os.path.exists(full_path):
                    os.remove(full_path)
                    return True
            return False
        except Exception:
            return False

    def get_public_url(self, file_key: str) -> str:
        return f"/{self.upload_dir}/{file_key}"


class AWSS3Storage(CloudStorage):
    def __init__(self):
        import boto3
        self.s3 = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_S3_REGION
        )
        self.bucket = settings.AWS_S3_BUCKET
        self.region = settings.AWS_S3_REGION

    def _generate_filename(self, original_filename: str, folder: str) -> str:
        ext = os.path.splitext(original_filename)[1] or ".jpg"
        unique_name = f"{datetime.now().strftime('%Y%m%d')}_{uuid.uuid4().hex[:8]}{ext}"
        return f"{folder}/{unique_name}"

    async def upload_file(self, file_content: bytes, filename: str, folder: str = "uploads") -> str:
        import asyncio
        file_key = self._generate_filename(filename, folder)
        
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: self.s3.put_object(
                Bucket=self.bucket,
                Key=file_key,
                Body=file_content,
                ContentType="image/jpeg"
            )
        )
        
        return self.get_public_url(file_key)

    async def delete_file(self, file_url: str) -> bool:
        import asyncio
        try:
            file_key = file_url.split(f"{self.bucket}.s3.amazonaws.com/")[-1]
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: self.s3.delete_object(Bucket=self.bucket, Key=file_key)
            )
            return True
        except Exception:
            return False

    def get_public_url(self, file_key: str) -> str:
        return f"https://{self.bucket}.s3.{self.region}.amazonaws.com/{file_key}"


class AliyunOSSStorage(CloudStorage):
    def __init__(self):
        import oss2
        self.auth = oss2.Auth(
            settings.ALI_OSS_ACCESS_KEY_ID,
            settings.ALI_OSS_ACCESS_KEY_SECRET
        )
        self.bucket = oss2.Bucket(
            self.auth,
            settings.ALI_OSS_ENDPOINT,
            settings.ALI_OSS_BUCKET
        )
        self.endpoint = settings.ALI_OSS_ENDPOINT
        self.bucket_name = settings.ALI_OSS_BUCKET

    def _generate_filename(self, original_filename: str, folder: str) -> str:
        ext = os.path.splitext(original_filename)[1] or ".jpg"
        unique_name = f"{datetime.now().strftime('%Y%m%d')}_{uuid.uuid4().hex[:8]}{ext}"
        return f"{folder}/{unique_name}"

    async def upload_file(self, file_content: bytes, filename: str, folder: str = "uploads") -> str:
        import asyncio
        file_key = self._generate_filename(filename, folder)
        
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: self.bucket.put_object(file_key, file_content)
        )
        
        return self.get_public_url(file_key)

    async def delete_file(self, file_url: str) -> bool:
        import asyncio
        try:
            file_key = file_url.split(f"{self.bucket_name}.{self.endpoint}/")[-1]
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: self.bucket.delete_object(file_key)
            )
            return True
        except Exception:
            return False

    def get_public_url(self, file_key: str) -> str:
        return f"https://{self.bucket_name}.{self.endpoint}/{file_key}"


class TencentCOSStorage(CloudStorage):
    def __init__(self):
        from qcloud_cos import CosConfig, CosS3Client
        self.config = CosConfig(
            Region=settings.TENCENT_COS_REGION,
            SecretId=settings.TENCENT_COS_SECRET_ID,
            SecretKey=settings.TENCENT_COS_SECRET_KEY
        )
        self.client = CosS3Client(self.config)
        self.bucket = settings.TENCENT_COS_BUCKET
        self.region = settings.TENCENT_COS_REGION

    def _generate_filename(self, original_filename: str, folder: str) -> str:
        ext = os.path.splitext(original_filename)[1] or ".jpg"
        unique_name = f"{datetime.now().strftime('%Y%m%d')}_{uuid.uuid4().hex[:8]}{ext}"
        return f"{folder}/{unique_name}"

    async def upload_file(self, file_content: bytes, filename: str, folder: str = "uploads") -> str:
        import asyncio
        file_key = self._generate_filename(filename, folder)
        
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: self.client.put_object(
                Bucket=self.bucket,
                Body=file_content,
                Key=file_key
            )
        )
        
        return self.get_public_url(file_key)

    async def delete_file(self, file_url: str) -> bool:
        import asyncio
        try:
            file_key = file_url.split(f"cos.{self.region}.myqcloud.com/")[-1]
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: self.client.delete_object(Bucket=self.bucket, Key=file_key)
            )
            return True
        except Exception:
            return False

    def get_public_url(self, file_key: str) -> str:
        return f"https://{self.bucket}.cos.{self.region}.myqcloud.com/{file_key}"


def get_storage() -> CloudStorage:
    storage_type = settings.CLOUD_STORAGE_TYPE.lower()
    
    if storage_type == "aws":
        return AWSS3Storage()
    elif storage_type == "ali":
        return AliyunOSSStorage()
    elif storage_type == "tencent":
        return TencentCOSStorage()
    else:
        return LocalStorage()
