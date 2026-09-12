"""Keep dependency updates from breaking the real password-hashing backend."""
from app.services.auth_service import AuthService


def test_password_hash_roundtrip():
    service = AuthService(None)
    password = "BaselineTestPassword123!"
    hashed = service.get_password_hash(password)
    assert hashed != password
    assert service.verify_password(password, hashed)
    assert not service.verify_password("WrongPassword123!", hashed)
