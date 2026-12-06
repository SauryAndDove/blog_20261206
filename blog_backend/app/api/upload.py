import os
import uuid
from flask import Blueprint, jsonify, request, current_app, send_from_directory
from app.utils.auth_util import jwt_required

upload_bp = Blueprint("upload", __name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@upload_bp.route("/api/upload/image", methods=["POST"])
@jwt_required
def upload_image():
    """上传单张图片，返回可访问的相对 URL"""
    if "file" not in request.files:
        return jsonify({"code": 400, "message": "未找到上传的文件字段(file)", "data": None}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"code": 400, "message": "未选择文件", "data": None}), 400

    if not allowed_file(file.filename):
        return jsonify({
            "code": 400,
            "message": f"不支持的文件格式，仅支持: {', '.join(ALLOWED_EXTENSIONS)}",
            "data": None
        }), 400

    # 用 UUID 重命名文件，避免中文名乱码或覆盖同名文件
    ext = file.filename.rsplit(".", 1)[1].lower()
    new_filename = f"{uuid.uuid4().hex}.{ext}"

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    file.save(os.path.join(upload_folder, new_filename))

    return jsonify({
        "code": 200,
        "message": "上传成功",
        "data": {
            "filename": new_filename,
            "url": f"/uploads/{new_filename}"
        }
    })


@upload_bp.route("/uploads/<filename>", methods=["GET"])
def serve_uploaded_file(filename):
    """访问已上传的图片"""
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], filename)