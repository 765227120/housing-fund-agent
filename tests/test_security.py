from app.security import RateLimiter, redact_pii


def test_redact_pii():
    text = "身份证 110101199001011234 手机 13800138000 卡号 6222020202020202020"
    redacted = redact_pii(text)
    assert "110101199001011234" not in redacted
    assert "13800138000" not in redacted
    assert "6222020202020202020" not in redacted


def test_rate_limiter():
    limiter = RateLimiter(limit=2, window_seconds=60)
    assert limiter.allow("s") is True
    assert limiter.allow("s") is True
    assert limiter.allow("s") is False
