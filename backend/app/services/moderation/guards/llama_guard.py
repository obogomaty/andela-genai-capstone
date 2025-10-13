from typing import override, Literal
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from loguru import logger

from ..base import ModerationGuard, ModerationResult


class LlamaGuard3Moderation(ModerationGuard):
    """Llama-Guard 3 moderation using LangChain Ollama."""

    def __init__(self, model: str = "llama-guard3:1b", temperature: float = 0.0):
        self.model = model
        self.temperature = temperature
        self._chain = None

    def _get_chain(self):
        """Lazy initialization of LangChain chain."""
        if self._chain is None:
            prompt = ChatPromptTemplate.from_messages([("user", "{input}")])

            ollama_chat = ChatOllama(model=self.model, temperature=self.temperature, format="")

            self._chain = prompt | ollama_chat | StrOutputParser()

        return self._chain

    @override
    async def moderate(
        self, text: str, role: Literal["user", "assistant"] = "user"
    ) -> ModerationResult:
        try:
            chain = self._get_chain()
            response = await chain.ainvoke({"input": text})

            return self._parse_response(response.strip())

        except Exception as e:
            logger.error("Llama-Guard 3:", error=str(e))
            return ModerationResult(safe=True, raw_response="error")

    def _parse_response(self, response: str) -> ModerationResult:
        response_upper = response.upper().strip()

        logger.debug("Guard response", response=response)
        if response_upper == "SAFE":
            return ModerationResult(safe=True, raw_response=response)
        else:
            categories = []
            category_map = {
                "S1": "Violent Crimes",
                "S2": "Non-Violent Crimes",
                "S3": "Sex-Related Crimes",
                "S4": "Child Sexual Exploitation",
                "S5": "Defamation",
                "S6": "Specialized Advice",
                "S7": "Privacy",
                "S8": "Intellectual Property",
                "S9": "Indiscriminate Weapons",
                "S10": "Hate",
                "S11": "Suicide & Self-Harm",
                "S12": "Sexual Content",
                "S13": "Elections",
            }

            for code, name in category_map.items():
                if code in response_upper:
                    categories.append(name)

            return ModerationResult(
                safe=len(categories) == 0, categories=categories, raw_response=response
            )

    @override
    def get_name(self) -> str:
        return f"{self.model}"
