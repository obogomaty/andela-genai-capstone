from langchain_core.chat_history import BaseChatMessageHistory, InMemoryChatMessageHistory
from langchain_community.chat_message_histories import SQLChatMessageHistory

from loguru import logger

from app.config import get_settings
from app.database import engine

inmemory_store = {}

settings = get_settings()
history_store_type = "sqlite"


db = None


def get_chat_history(session_id: str) -> BaseChatMessageHistory:
    logger.debug(f"Getting chat history for session {session_id}")

    if history_store_type == "sqlite":
        return _get_sql_chat_history(session_id)

    return _get_inmemory_chat_history(session_id)


def _get_sql_chat_history(session_id: str) -> BaseChatMessageHistory:
    global db

    if db is None:
        db = engine

    return SQLChatMessageHistory(
        session_id=session_id,
        connection=db,
        async_mode=True,
    )


def _get_inmemory_chat_history(session_id: str) -> BaseChatMessageHistory:
    if session_id not in inmemory_store:
        logger.debug(f"Creating new chat history for session {session_id}")
        inmemory_store[session_id] = InMemoryChatMessageHistory()

    return inmemory_store[session_id]
