import asyncio
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import text

from loguru import logger

from app.config import AppSettings


class HealthService:
    def __init__(
        self,
        *,
        settings: AppSettings,
        db: AsyncSession,
    ):
        self.settings = settings
        self.db = db

    async def run_liveness_checks(self) -> dict[str, Any]:
        timestamp = datetime.now(timezone.utc).isoformat()
        return {
            "status": "healthy",
            "timestamp": timestamp,
        }

    async def run_readiness_checks(self) -> dict[str, Any]:
        checks = {
            "database": self._db_check(),
        }
        results = await asyncio.gather(*checks.values())
        logger.debug(f"Health checks completed: {results}")

        overall_health = True
        report = {}
        for name, result in zip(checks.keys(), results):
            overall_health = overall_health and result["healthy"]
            report[name] = result

        timestamp = datetime.now(timezone.utc).isoformat()
        statuses = {True: "healthy", False: "unhealthy"}
        return {
            "status": statuses[overall_health],
            "timestamp": timestamp,
            "details": report,
        }

    async def _db_check(self):
        try:
            _ = await self.db.execute(text("SELECT 1"))
            return {"healthy": True}
        except Exception as e:
            return {"healthy": False, "detail": str(e)}
