from types import SimpleNamespace
from unittest.mock import AsyncMock
from datetime import timedelta
import pytest
from fastapi import HTTPException
from app.services.auth_service import AuthService
from app.api.dependencies import get_current_user
from app.core.admin_auth import get_current_admin_user


@pytest.mark.asyncio
async def test_token_purposes_and_expiration():
    service = AuthService(None)
    claims = {"sub": "learner", "email": "learner@example.com"}
    assert await service.verify_token(service.create_access_token(claims))
    assert await service.verify_token(service.create_refresh_token(claims)) is None
    assert await service.verify_token(service.create_access_token(claims, timedelta(seconds=-1))) is None
    assert await service.refresh_access_token(service.create_access_token(claims)) is None


@pytest.mark.asyncio
@pytest.mark.parametrize("active", [True, False, None])
async def test_refresh_requires_current_active_user(active):
    user = None if active is None else SimpleNamespace(is_active=active, email="new@example.com")
    db = SimpleNamespace(get=AsyncMock(return_value=user))
    service = AuthService(db)
    token = service.create_refresh_token({"sub": "learner", "email": "old@example.com"})
    result = await service.refresh_access_token(token)
    assert bool(result) is (active is True)
    if result:
        assert (await service.verify_token(result.access_token)).email == "new@example.com"


@pytest.mark.asyncio
async def test_access_resolves_subject_and_rejects_disabled_user():
    user = SimpleNamespace(is_active=True, email="new@example.com")
    db = SimpleNamespace(get=AsyncMock(return_value=user))
    token = AuthService(None).create_access_token({"sub": "learner", "email": "old@example.com"})
    assert await get_current_user(token, db) is user
    assert db.get.call_args.args[1] == "learner"
    user.is_active = False
    with pytest.raises(HTTPException) as exc:
        await get_current_user(token, db)
    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_admin_dependency_rejects_learner():
    with pytest.raises(HTTPException) as exc:
        await get_current_admin_user(SimpleNamespace(is_admin=False))
    assert exc.value.status_code == 403
    admin = SimpleNamespace(is_admin=True)
    assert await get_current_admin_user(admin) is admin


@pytest.mark.asyncio
async def test_refresh_http_json_contract():
    from fastapi import FastAPI
    from httpx import AsyncClient
    from app.api.v1.endpoints.auth import router
    from app.core.database import get_db
    app = FastAPI()
    app.include_router(router)
    db = SimpleNamespace(get=AsyncMock(return_value=SimpleNamespace(is_active=True, email="learner@example.com")))
    app.dependency_overrides[get_db] = lambda: db
    token = AuthService(None).create_refresh_token({"sub": "learner", "email": "learner@example.com"})
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/refresh", json={"refresh_token": token})
        assert response.status_code == 200
        assert response.json()["access_token"]
        assert (await client.post("/refresh", json={"refresh_token": "invalid"})).status_code == 401
        assert (await client.post("/refresh", json={})).status_code == 422


@pytest.mark.asyncio
async def test_approval_route_rejects_anonymous_and_learner():
    from fastapi import FastAPI
    from httpx import AsyncClient
    from app.api.v1.endpoints.audio_library import router, get_audio_service
    from app.api.dependencies import get_current_user
    app = FastAPI()
    app.include_router(router)
    service = SimpleNamespace(approve_recording=AsyncMock())
    app.dependency_overrides[get_audio_service] = lambda: service
    async with AsyncClient(app=app, base_url="http://test") as client:
        assert (await client.patch("/recordings/example/approve?approved=true")).status_code == 401
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(is_admin=False)
        assert (await client.patch("/recordings/example/approve?approved=true")).status_code == 403
        service.approve_recording.assert_not_awaited()
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(is_admin=True)
        service.approve_recording.return_value = {
            "id": "example", "speaker_id": "speaker", "text": "hello", "language": "en",
            "duration_ms": 1000, "recorded_at": "2026-09-13T00:00:00", "source": "user_upload",
        }
        assert (await client.patch("/recordings/example/approve?approved=true")).status_code == 200
        service.approve_recording.assert_awaited_once_with("example", True, None)


@pytest.mark.asyncio
async def test_admin_flag_persists_and_defaults_false(db_session, test_user):
    assert test_user.is_admin is False
    test_user.is_admin = True
    await db_session.commit()
    await db_session.refresh(test_user)
    assert test_user.is_admin is True
