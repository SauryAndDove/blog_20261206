import os
from flask import Flask, jsonify
from flask_cors import CORS

from app.config import Config
from app.extensions import mongo
from app.models.user import User
from app.utils.json_util import MongoJSONProvider
from app.api import (
    anniversaries_bp,
    articles_bp,
    auth_bp,
    nav_links_bp,
    photos_bp,
    settings_bp,
    upload_bp,
)


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.url_map.strict_slashes = False
    CORS(app)

    # 替换 Flask JSON Provider，解决 ObjectId 和 datetime 序列化问题
    app.json = MongoJSONProvider(app)

    # 配置图片上传目录（放在项目根目录 blog_backend/uploads 下）
    upload_folder = os.path.join(os.path.dirname(app.root_path), "uploads")
    os.makedirs(upload_folder, exist_ok=True)
    app.config["UPLOAD_FOLDER"] = upload_folder

    # 初始化 MongoDB 并确保管理员密码已哈希
    mongo.init_app(Config.get_mongo_uri(), db_name=Config.MONGO_DB_NAME)
    User.ensure_admin_password(Config.ADMIN_INIT_PASSWORD)

    # 注册路由蓝图
    app.register_blueprint(auth_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(articles_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(nav_links_bp)
    app.register_blueprint(anniversaries_bp)
    app.register_blueprint(photos_bp)

    # 拦截文件超过 15MB 的报错，统一返回 JSON
    @app.errorhandler(413)
    def file_too_large(e):
        return jsonify({"code": 413, "message": "上传文件大小不能超过 15MB", "data": None}), 413

    @app.route("/", methods=["GET"])
    def index():
        return "Blog Backend is running with App Factory!"

    return app
