from enum import StrEnum


class VectorStoreProvider(StrEnum):
    CHROMA = "chroma"


class ChromaMode(StrEnum):
    CLOUD = "cloud"
    IN_MEMORY = "in-memory"
    PERSISTENT = "persistent"


class EmbeddingProvider(StrEnum):
    OLLAMA = "ollama"
    GOOGLE = "google"
    OPENAI = "openai"


class LLMProvider(StrEnum):
    OLLAMA = "ollama"
    OPENAI = "openai"
    GOOGLE = "google"


class ModerationGuard(StrEnum):
    NONE = "none"
    LLAMA_GUARD = "llama-guard"
    OPENAI = "openai"


class LLMPromptInjectionDefence(StrEnum):
    NONE = "none"
    BASIC = "basic"
    ADVANCED = "advanced"


class SubscriptionPlan(StrEnum):
    FREE = "free"
    BASIC = "basic"
    PREMIUM = "premium"


class DocumentStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class LearningActivityType(StrEnum):
    FLASHCARD = "flashcard"
    MULTIPLE_CHOICE_QUESTION = "mcq"
    FILL_IN_THE_BLANK = "fitb"
    TRUE_FALSE = "tf"


class ActivityCreator(StrEnum):
    USER = "user"
    AI = "ai"


class ChatPersona(StrEnum):
    Socratic = "socratic"
    Direct = "direct"
    Encouraging = "encouraging"
    Academic = "academic"
    Casual = "casual"


class EmailProvider(StrEnum):
    CONSOLE = "console"
    MAILERSEND = "mailersend"


class CacheProvider(StrEnum):
    MEMORY = "memory"
    NONE = "none"
