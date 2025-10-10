import pytest
from datetime import datetime

from app.models import User
from app.repositories.base import GenericRepository

pytestmark = pytest.mark.skip("All tests in this file are temporarily ignored.")


@pytest.mark.asyncio
async def test_create_user(db_session):
    repo = GenericRepository(User, db_session)

    user = User(email="test@example.com")
    await repo.create(user)
    assert user.id is not None
    assert isinstance(user.created_at, datetime)
    assert user.updated_at is None


@pytest.mark.asyncio
async def test_get_user(db_session):
    repo = GenericRepository(User, db_session)

    user = User(email="test1@example.com")
    await repo.create(user)

    fetched = await repo.get(user.id)
    assert fetched is not None
    assert fetched.email == user.email

    not_found = await repo.get("unknown-id")
    assert not_found is None


@pytest.mark.asyncio
async def test_update_user(db_session):
    repo = GenericRepository(User, db_session)

    user = User(email="test2@example.com")
    await repo.create(user)

    updated = await repo.update(user.id, {"email": "updated@example.com"})
    assert updated is not None
    assert updated.email == "updated@example.com"

    # Invalid field should be ignored
    updated = await repo.update(
        user.id, {"invalid_field": "ignored", "email": "updated2@example.com"}
    )
    assert updated is not None
    assert updated.email == "updated2@example.com"

    not_found = await repo.update("unknown-id", {"email": "invalid@example.com"})
    assert not_found is None


@pytest.mark.asyncio
async def test_delete_user(db_session):
    repo = GenericRepository(User, db_session)

    user = User(email="test3@example.com")
    await repo.create(user)

    deleted = await repo.delete(user.id)
    assert deleted
    # assert deleted.email == user.email

    deleted = await repo.delete("unknown-id")
    assert not deleted


@pytest.mark.asyncio
async def test_list_users(db_session):
    repo = GenericRepository(User, db_session)

    users = [
        User(email="test1@local.com"),
        User(email="test2@local.com"),
        User(email="test3@local.com"),
    ]

    for user in users:
        await repo.create(user)

    list = await repo.get_list()
    assert len(list) >= len(users)
