from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import ConfigurableField
from langchain_core.runnables.utils import AnyConfigurableField
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain.globals import set_verbose, set_debug

from app.logger import logger
from app.config import AppSettings
from app.enums import LLMProvider

# set_verbose(True)
# set_debug(True)
_llm_model = None


def get_llm(settings: AppSettings) -> BaseChatModel:
    global _llm_model

    if _llm_model is not None:
        return _llm_model

    logger.debug("Initializing LLM model")
    sts = settings.llm

    # configurable_fields = defaultdict(AnyConfigurableField)
    configurable_fields: dict[str, AnyConfigurableField] = {}
    logger.info("Initializing LLM model with provider: {} Config: {}", sts.PROVIDER, sts)
    match sts.PROVIDER:
        case LLMProvider.OLLAMA:
            _llm_model = ChatOllama(
                base_url=sts.OLLAMA_BASE_URL or None,
                model=sts.OLLAMA_MODEL,
                temperature=sts.OLLAMA_TEMPERATURE,
            )

        case LLMProvider.OPENAI:
            _llm_model = ChatOpenAI(
                api_key=sts.OPENAI_API_KEY,
                base_url=sts.OPENAI_BASE_URL or None,
                model=sts.OPENAI_MODEL,
                temperature=sts.OPENAI_TEMPERATURE,
                max_completion_tokens=sts.OPENAI_MAX_TOKENS,
            )

            configurable_fields = {
                "model_name": ConfigurableField(id="model_name", name="model name"),
            }

        case LLMProvider.GOOGLE:
            _llm_model = ChatGoogleGenerativeAI(
                google_api_key=sts.GOOGLE_API_KEY,
                model=sts.GOOGLE_MODEL,
                temperature=sts.GOOGLE_TEMPERATURE,
                max_output_tokens=sts.GOOGLE_MAX_TOKENS,
            )

            configurable_fields = {"model": ConfigurableField(id="model_name", name="model name")}

        # case _:
        #     raise Exception(f"Unknown LLM provider: {sts.PROVIDER}")

    return _llm_model.configurable_fields(**configurable_fields)
