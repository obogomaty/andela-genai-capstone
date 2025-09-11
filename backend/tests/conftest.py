import os
import sys
from typing import AsyncGenerator

from pathlib import Path

# import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

# Add the backend directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["DEBUG"] = "False"
os.environ["EMAIL_PROVIDER"] = "console"
os.environ["JWT_SECRET_KEY"] = "c335c26eed3bbb2f5d602d02741619e01b339cdd6faae71842e05c42ca1f5038"

from app.database import init_db, close_db, get_session

pytest_plugins = ["fixtures.user"]


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_db():
    await init_db()
    yield
    await close_db()


@pytest_asyncio.fixture  # (scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_session():
        yield session
