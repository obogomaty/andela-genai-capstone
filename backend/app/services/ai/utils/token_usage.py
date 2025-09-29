from typing import override
from pydantic import BaseModel

from langchain.callbacks.base import BaseCallbackHandler
from langchain_core.outputs import LLMResult

from app.logger import logger


class TokenUsage(BaseModel):
    input_tokens: int
    output_tokens: int

    def compute_total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class TokenUsageCallback(BaseCallbackHandler):
    def __init__(self):
        self.usage = TokenUsage(input_tokens=0, output_tokens=0, total_tokens=0)

    @override
    def on_llm_end(self, response: LLMResult, **kwargs):
        logger.debug("Collecting token usage")
        logger.debug(response)
        if response.llm_output and "token_usage" in response.llm_output:
            logger.debug(" -> from response.llm_output")
            usage: dict[str, int] = response.llm_output["token_usage"]
            self.usage.input_tokens += usage.get("prompt_tokens", 0)
            self.usage.output_tokens += usage.get("completion_tokens", 0)
        elif hasattr(response, "generations") and response.generations:
            logger.debug(" -> from response.generations")
            # Try to get from first generation's message
            gen = response.generations[0][0]
            if hasattr(gen, "message") and hasattr(gen.message, "usage_metadata"):
                um = gen.message.usage_metadata
                self.usage.input_tokens += um.get("input_tokens", 0)
                self.usage.output_tokens += um.get("output_tokens", 0)

        logger.debug(
            f"📊 Token usage: {self.usage.input_tokens} input tokens, {self.usage.output_tokens} output tokens, {self.usage.compute_total_tokens()} total tokens"
        )
