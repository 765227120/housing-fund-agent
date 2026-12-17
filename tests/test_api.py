from fastapi.testclient import TestClient

from app.main import app


def test_chat_api():
    with TestClient(app) as client:
        resp = client.post(
            "/v1/chat",
            json={"session_id": "test-api", "message": "我在北京，已经办完退休了，没有贷款，账户封存，能取吗？"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["verdict"] == "eligible"
        assert body["citations"]


def test_readyz():
    with TestClient(app) as client:
        resp = client.get("/readyz")
        assert resp.status_code == 200
        assert resp.json()["facts"] >= 1


def test_chat_stream_api():
    with TestClient(app) as client:
        with client.stream(
            "POST",
            "/v1/chat/stream",
            json={"session_id": "test-stream", "message": "北京，退休了，没贷款，账户封存，能取吗？"},
        ) as resp:
            assert resp.status_code == 200
            body = "".join(resp.iter_text())
            assert "event: done" in body
            assert "event: delta" in body


def test_version_and_trace_header():
    with TestClient(app) as client:
        version = client.get("/v1/version")
        assert version.status_code == 200
        assert "version" in version.json()
        resp = client.post(
            "/v1/chat",
            json={"session_id": "test-trace", "message": "你能做什么？"},
        )
        assert resp.status_code == 200
        assert resp.headers.get("x-trace-id")


def test_ui_page():
    with TestClient(app) as client:
        resp = client.get("/ui/")
        assert resp.status_code == 200
        assert "离退休公积金政策咨询智能体" in resp.text
