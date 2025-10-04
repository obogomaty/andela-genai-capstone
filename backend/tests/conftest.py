import os
import sys
import tempfile
from collections.abc import AsyncGenerator

from pathlib import Path

import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

# Add the backend directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

_temp_upload_dir = tempfile.mkdtemp(prefix="pytest_uploads_")
_temp_data_dir = tempfile.mkdtemp(prefix="pytest_data_")

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["DEBUG"] = "false"
os.environ["EMAIL_PROVIDER"] = "console"
os.environ["JWT_SECRET_KEY"] = "c335c26eed3bbb2f5d602d02741619e01b339cdd6faae71842e05c42ca1f5038"
os.environ["UPLOAD_DIR"] = _temp_upload_dir
os.environ["DATA_DIR"] = _temp_data_dir
os.environ["OTEL_SDK_DISABLED"] = "true"
os.environ["CORS_ALLOW_ORIGINS"] = '["http://localhost:3000"]'

from app.database import init_db, close_db, get_session  # noqa E402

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
