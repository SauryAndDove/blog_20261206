"""后端全接口自检脚本（基于 Flask test_client，自动清理测试数据）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app import create_app


def run_checks():
    app = create_app()
    client = app.test_client()

    # 1. 未登录写操作必须 401
    assert client.post("/api/articles", json={"title": "x"}).status_code == 401
    assert client.put("/api/settings", json={"notice": "x"}).status_code == 401
    assert client.post("/api/nav-links", json={"title": "x", "url": "https://a.com"}).status_code == 401
    assert client.post("/api/anniversaries", json={"title": "x", "date": "2026-01-01"}).status_code == 401
    assert client.post("/api/photos", json={"url": "/uploads/x.png"}).status_code == 401

    # 2. 管理员登录 & /me
    init_pw = app.config["ADMIN_INIT_PASSWORD"]
    res = client.post("/api/auth/login", json={"username": "admin", "password": init_pw})
    assert res.status_code == 200, res.get_json()
    token = res.get_json()["data"]["token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200 and me.get_json()["data"]["username"] == "admin"

    # 3. 站点设置读写
    s_get = client.get("/api/settings")
    assert s_get.status_code == 200 and "blog_name" in s_get.get_json()["data"]

    # 4. 文章搜索、统计、归档
    assert client.get("/api/articles?q=MongoDB").status_code == 200
    meta = client.get("/api/articles/meta").get_json()["data"]
    assert "categories" in meta and "tags" in meta and "total_articles" in meta
    assert client.get("/api/articles/archive").status_code == 200

    # 5. 草稿隔离、后台读取不增阅读量、软删除、恢复、彻底删除
    r_create = client.post("/api/articles", headers=headers, json={
        "title": "__test_draft__", "content": "hello", "is_published": False,
    })
    assert r_create.status_code == 201
    aid = r_create.get_json()["data"]["id"]

    assert client.get(f"/api/articles/{aid}").status_code == 404  # 前台不可见草稿
    admin_detail = client.get(f"/api/articles/admin/{aid}", headers=headers)
    assert admin_detail.status_code == 200 and admin_detail.get_json()["data"]["views"] == 0

    assert client.delete(f"/api/articles/{aid}", headers=headers).status_code == 200
    trash = client.get("/api/articles/admin?status=trash", headers=headers).get_json()["data"]["items"]
    assert any(a["_id"] == aid for a in trash)

    assert client.post(f"/api/articles/{aid}/restore", headers=headers).status_code == 200
    assert client.delete(f"/api/articles/{aid}/permanent", headers=headers).status_code == 200

    # 6. 导航页 CRUD
    r_nav = client.post("/api/nav-links", headers=headers, json={
        "title": "GitHub", "url": "https://github.com", "category": "开发工具",
    })
    assert r_nav.status_code == 201
    nid = r_nav.get_json()["data"]["id"]
    nav_list = client.get("/api/nav-links").get_json()["data"]
    assert any(x["_id"] == nid for x in nav_list["items"])
    assert client.put(f"/api/nav-links/{nid}", headers=headers, json={"sort_order": 1}).status_code == 200
    assert client.delete(f"/api/nav-links/{nid}", headers=headers).status_code == 200

    # 7. 纪念日 CRUD + 日期校验
    assert client.post("/api/anniversaries", headers=headers, json={
        "title": "bad", "date": "2026/01/01",
    }).status_code == 400
    r_ann = client.post("/api/anniversaries", headers=headers, json={
        "title": "建站纪念日", "date": "2026-12-04", "mode": "countup", "is_pinned": True,
    })
    assert r_ann.status_code == 201
    ann_id = r_ann.get_json()["data"]["id"]
    assert any(x["_id"] == ann_id for x in client.get("/api/anniversaries").get_json()["data"]["items"])
    assert client.put(f"/api/anniversaries/{ann_id}", headers=headers, json={"mode": "annual"}).status_code == 200
    assert client.delete(f"/api/anniversaries/{ann_id}", headers=headers).status_code == 200

    # 8. 照片墙 CRUD（支持多图轮播 urls）
    r_photo = client.post("/api/photos", headers=headers, json={
        "urls": ["/uploads/demo1.jpg", "/uploads/demo2.jpg"],
        "title": "校园日落",
        "album": "日常",
        "taken_at": "2026-12-06",
    })
    assert r_photo.status_code == 201
    pid = r_photo.get_json()["data"]["id"]
    p_list = client.get("/api/photos").get_json()["data"]
    matched = next((x for x in p_list["items"] if x["_id"] == pid), None)
    assert matched and len(matched["urls"]) == 2 and "日常" in p_list["albums"]
    assert client.put(f"/api/photos/{pid}", headers=headers, json={"title": "校园晚霞"}).status_code == 200
    assert client.delete(f"/api/photos/{pid}", headers=headers).status_code == 200

    print("ALL BACKEND CHECKS PASSED!")


if __name__ == "__main__":
    run_checks()
