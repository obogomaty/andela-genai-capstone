from typing import Annotated
from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.enums import LLMProvider, LLMPromptInjectionDefence
from .utils import validate_required_fields


class LLMSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROVIDER: Annotated[LLMProvider, Field(default=LLMProvider.OLLAMA, alias="LLM_PROVIDER")]
    PROMPT_INJECTION_DEFENCE: Annotated[
        LLMPromptInjectionDefence,
        Field(default=LLMPromptInjectionDefence.BASIC, alias="LLM_PROMPT_INJECTION_DEFENCE"),
    ]

    # TEMPERATURE: Annotated[float, Field(default=0.7, ge=0.0, le=2.0)]
    # MAX_TOKENS: Annotated[int, Field(default=1000, ge=1)]

    # Ollama
    OLLAMA_BASE_URL: Annotated[str, Field(default="http://localhost:11434")]
    OLLAMA_MODEL: Annotated[str, Field(default="")]
    OLLAMA_TEMPERATURE: Annotated[float, Field(default=0.7, ge=0.0, le=2.0)]
    OLLAMA_MAX_TOKENS: Annotated[int, Field(default=1000, ge=1)]

    # Google
    GOOGLE_API_KEY: Annotated[SecretStr, Field(default="")]
    # GOOGLE_BASE_URL: Annotated[str, Field(default="https://generativelanguage.googleapis.com/v1beta2")]
    GOOGLE_MODEL: Annotated[str, Field(default="")]
    GOOGLE_TEMPERATURE: Annotated[float, Field(default=0.7, ge=0.0, le=2.0)]
    GOOGLE_MAX_TOKENS: Annotated[int, Field(default=1000, ge=1)]

    # OpenAI
    OPENAI_API_KEY: Annotated[SecretStr, Field(default="")]
    OPENAI_BASE_URL: Annotated[str, Field(default="https://api.openai.com/v1")]
    OPENAI_MODEL: Annotated[str, Field(default="")]
    OPENAI_TEMPERATURE: Annotated[float, Field(default=0.7, ge=0.0, le=2.0)]
    OPENAI_MAX_TOKENS: Annotated[int, Field(default=1000, ge=1)]

    @model_validator(mode="after")
    def validate_provider_config(self):
        if self.PROVIDER == LLMProvider.OPENAI:
            return self._validate_openai()
        elif self.PROVIDER == LLMProvider.GOOGLE:
            return self._validate_google()

        return self

    def _validate_openai(self):
        required_fields = {
            "OPENAI_API_KEY": self.OPENAI_API_KEY.get_secret_value(),
            "OPENAI_MODEL": self.OPENAI_MODEL,
            "OPENAI_TEMPERATURE": self.OPENAI_TEMPERATURE,
            "OPENAI_MAX_TOKENS": self.OPENAI_MAX_TOKENS,
        }
        validate_required_fields(
            required_fields, "{field}" + f" must be set for '{self.PROVIDER}' provider"
        )
        return self

    def _validate_google(self):
        required_fields = {
            "GOOGLE_API_KEY": self.GOOGLE_API_KEY.get_secret_value(),
            "GOOGLE_MODEL": self.GOOGLE_MODEL,
            "GOOGLE_TEMPERATURE": self.GOOGLE_TEMPERATURE,
            "GOOGLE_MAX_TOKENS": self.GOOGLE_MAX_TOKENS,
        }
        validate_required_fields(
            required_fields, "{field}" + f" must be set for '{self.PROVIDER}' provider"
        )
        return self
