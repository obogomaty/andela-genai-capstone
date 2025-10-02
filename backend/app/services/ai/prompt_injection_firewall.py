from loguru import logger

from app.utils import basic_prompt_injection_detection, advanced_prompt_injection_detection
from app.config import AppSettings
from app.enums import LLMPromptInjectionDefence


class PromptInjectionFirewall:
    def __init__(self, settings: AppSettings):
        self.prompt = ""
        self.settings = settings

    def check(self, prompt: str) -> bool:
        """
        Process the prompt and return a tuple of whether it is malicious and the processed prompt.

        Args:
            prompt (str): The prompt to be processed.

        Returns:
            bool: True means the prompt is not malicious.
        """
        sts = self.settings.llm

        is_malicious = False
        if sts.PROMPT_INJECTION_DEFENCE == LLMPromptInjectionDefence.BASIC:
            is_malicious = basic_prompt_injection_detection(prompt)
        elif sts.PROMPT_INJECTION_DEFENCE == LLMPromptInjectionDefence.ADVANCED:
            try:
                is_malicious = advanced_prompt_injection_detection(prompt)
            except Exception as e:
                logger.error(
                    f"Advanced prompt injection detection failed, falling back to basic detection: {e}"
                )
                is_malicious = basic_prompt_injection_detection(prompt)

        return not is_malicious
