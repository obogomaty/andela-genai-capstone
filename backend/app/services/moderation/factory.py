from app.config import AppSettings
from app.enums import ModerationGuard as ModerationGuardType
from .base import ModerationGuard
from .guards.llama_guard import LlamaGuard3Moderation
from .guards.openai_guard import OpenAIModeration

_guard: ModerationGuard | None = None


def create_moderation_guard(settings: AppSettings) -> ModerationGuard | None:
    global _guard

    if _guard is not None:
        return _guard

    sts = settings.moderation

    if sts.GUARD == ModerationGuardType.NONE:
        return None
    elif sts.GUARD == ModerationGuardType.LLAMA_GUARD:
        _guard = LlamaGuard3Moderation(model=sts.LLAMA_GUARD_MODEL)
    elif sts.GUARD == ModerationGuardType.OPENAI:
        _guard = OpenAIModeration(settings)
    else:
        raise ValueError(f"Unsupported moderation guard: {sts.GUARD}")

    return _guard
