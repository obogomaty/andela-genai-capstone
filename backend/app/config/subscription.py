from typing import Annotated

from pydantic import (
    Field,
)
from pydantic_settings import BaseSettings, SettingsConfigDict
from loguru import logger
from app.enums import SubscriptionPlan


class SubscriptionSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    TOKEN_QUOTAS: Annotated[
        str,
        Field(default="", alias="SUBSCRIPTION_TOKEN_QUOTAS"),
    ]

    def get_token_quota(self, plan: SubscriptionPlan) -> int:
        token_quotas = self.parse_token_quotas(self.TOKEN_QUOTAS)
        return token_quotas.get(plan.value, 0)

    def parse_token_quotas(self, v: str) -> dict[str, int]:
        quotas_dict: dict[str, int] = {}
        if not v.strip():
            return quotas_dict

        for item in v.split(","):
            plan, quota = item.split(":")
            try:
                SubscriptionPlan(plan.strip())

                quotas_dict[plan.strip()] = int(quota.strip().replace("_", ""))
            except ValueError:
                logger.debug(f"Invalid subscription plan: {plan} from {item}")
        return quotas_dict
