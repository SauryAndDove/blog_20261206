import os
import urllib.parse
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))


class Config:
    MONGO_HOST = os.getenv("MONGO_HOST", "127.0.0.1")
    MONGO_USER = os.getenv("MONGO_USER", "")
    MONGO_PASS = os.getenv("MONGO_PASS", "")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "my_blog")

    JWT_SECRET = os.getenv("JWT_SECRET", "dev-blog-jwt-secret")
    JWT_EXPIRES_HOURS = int(os.getenv("JWT_EXPIRES_HOURS", "168"))
    ADMIN_INIT_PASSWORD = os.getenv("ADMIN_INIT_PASSWORD", "admin123456")

    MAX_CONTENT_LENGTH = 15 * 1024 * 1024  # 15MB，兼容照片墙原图上传

    @classmethod
    def get_mongo_uri(cls):
        username = urllib.parse.quote_plus(cls.MONGO_USER)
        password = urllib.parse.quote_plus(cls.MONGO_PASS)
        return f"mongodb://{username}:{password}@{cls.MONGO_HOST}:27017/?authSource=admin"
