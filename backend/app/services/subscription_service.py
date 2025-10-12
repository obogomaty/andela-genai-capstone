import calendar
from datetime import datetime, timezone
from dataclasses import dataclass

from loguru import logger

from app.config import AppSettings
from app.models import User
from app.repositories import AITokenTrackerRepository
from app.services.cache import CacheService
from app.exceptions import TokensQuotaExceeded
from app.telemetry import metrics
from app.utils import convert_to_utc


@dataclass
class PlanDetails:
    max_tokens_per_billing_cycle: int


class SubscriptionService:
    def __init__(
        self,
        *,
        settings: AppSettings,
        cache: CacheService,
        token_tracker_repo: AITokenTrackerRepository,
    ):
        self.settings = settings
        self.cache = cache
        self.token_tracker_repo = token_tracker_repo

        logger.info("Subscription Service initialized")

    def _tokens_used_key(self, user_id: str) -> str:
        return f"users:{user_id}:tokens_used"

    async def validate_tokens_quota(self, user: User):
        """
        Validate if the user has exceeded their token quota.

        throws TokensQuotaExceeded if the user has exceeded their token quota.
        """
        key = self._tokens_used_key(user.id)
        log = logger.bind(user_id=user.id)

        tokens_used = await self.cache.get(key)
        plan = await self.get_user_plan_details(user)
        log.debug("Plan details", plan=plan)
        quota = plan.max_tokens_per_billing_cycle

        is_unlimited = quota == 0
        if is_unlimited:
            return

        if tokens_used is None:
            tokens_used = await self.token_tracker_repo.get_total_tokens_this_month(user.id)
            await self.cache.set(key, tokens_used)
        log.info(
            "Total used token in billing cycle",
            tokens=tokens_used,
            quota=quota,
        )
        within_quota = tokens_used < plan.max_tokens_per_billing_cycle
        if not within_quota:
            log.info("User exceeded token quota", quota=quota, tokens_used=tokens_used)
            await self._record_quota_exceeded(user)
            raise TokensQuotaExceeded(
                f"User exceeded token quota. quota={quota:,} usage={tokens_used:,}"
            )

    async def update_tokens_used(self, user_id: str, new_tokens_used: int) -> None:
        key = self._tokens_used_key(user_id)
        total_tokens_user_per_billing_cycle = await self.cache.get(key) or 0

        await self.cache.set(key, total_tokens_user_per_billing_cycle + new_tokens_used)

    async def get_user_plan_details(self, user: User) -> PlanDetails:
        token_quota = self.settings.subscription.get_token_quota(user.plan)
        return PlanDetails(max_tokens_per_billing_cycle=token_quota)

    async def _record_quota_exceeded(self, user: User) -> None:
        key = f"users:{user.id}:tokens_exceeded"

        recorded = await self.cache.get(key)
        if not recorded:
            metrics.record_quota_exceeded(user.plan)
            ttl = self._get_seconds_until_next_billing_cycle(user)
            logger.debug(f"Storing tokens exceeded in cache for {ttl} seconds", user_id=user.id)
            await self.cache.set(key, True, ttl=ttl)

    def _get_seconds_until_next_billing_cycle(self, _: User) -> int:
        now = datetime.now(timezone.utc)
        return calculate_ttl_seconds(get_end_of_month(now.year, now.month))


def calculate_ttl_seconds(next_billing_cycle_end: datetime) -> int:
    """
    Calculates the TTL in seconds until the next billing cycle end date.

    Args:
        next_billing_cycle_end: A timezone-aware or naive datetime object
                                representing the end of the billing cycle.

    Returns:
        The TTL in seconds. Returns 0 if the end date is in the past.
    """
    now = datetime.now(timezone.utc)
    if next_billing_cycle_end > now:
        time_difference = next_billing_cycle_end - now
        return int(time_difference.total_seconds())
    return 0


def get_end_of_month(year: int, month: int) -> datetime:
    """Returns a datetime object for the last second of the given month."""

    _, last_day = calendar.monthrange(year, month)

    return convert_to_utc(datetime(year, month, last_day, 23, 59, 59, 999999))
