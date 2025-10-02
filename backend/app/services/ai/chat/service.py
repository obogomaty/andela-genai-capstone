from typing import final
from time import time

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import BaseChatMessageHistory, InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain.agents import (
    create_tool_calling_agent,
    AgentExecutor,
)
from langchain.tools.retriever import create_retriever_tool

from fastapi import BackgroundTasks

from loguru import logger
from app.config import AppSettings
from app.utils import clean_input
from app.repositories import CourseRepository, DocumentRepository, AITokenTrackerRepository
from app.services.ai.common import get_vector_store
from app.services.ai.chat.prompts import get_system_prompt
from app.services.ai.chat.tools import create_study_notes_inventory_tool
from app.services.ai.utils import TokenUsageCallback, TokenUsageTrackerMixin
from app.services.ai.prompt_injection_firewall import PromptInjectionFirewall
from app.services.ai.exceptions import PromptInjectionException

from app.telemetry.metrics import record_ai_request
from app.telemetry.tracing import trace_ai_operation, add_llm_span_attributes

history_store = {}
history = InMemoryChatMessageHistory()


def get_chat_history(session_id: str) -> BaseChatMessageHistory:
    logger.info(f"Getting chat history for session {session_id}")

    if session_id not in history_store:
        logger.debug(f"Creating new chat history for session {session_id}")
        history = InMemoryChatMessageHistory()
        # history.add_user_message("My name is Ako!")
        history_store[session_id] = history
    return history_store[session_id]


def format_documents(documents):
    logger.info(f"Formatting documents: {len(documents)}")
    return "\n".join([f"{doc.metadata['title']}: {doc.page_content}" for doc in documents])


@final
class ChatService(TokenUsageTrackerMixin):
    def __init__(
        self,
        *,
        settings: AppSettings,
        chat_model: BaseChatModel,
        course_repo: CourseRepository,
        document_repo: DocumentRepository,
        token_tracker_repo: AITokenTrackerRepository,
        prompt_injection_firewall: PromptInjectionFirewall,
    ):
        self.settings = settings
        self.course_repo = course_repo
        self.document_repo = document_repo
        self.token_tracker_repo = token_tracker_repo
        self.llm = chat_model
        self.vector_store = get_vector_store(settings)
        self.prompt_injection_firewall = prompt_injection_firewall

    async def chat_v2(
        self, user_id: str, course_id: str, message: str, background_tasks: BackgroundTasks
    ) -> str:
        """Chat with course documents using RAG"""
        processed_message = clean_input(message)
        is_safe = self.prompt_injection_firewall.check(processed_message)
        if not is_safe:
            logger.warning(
                "Prompt injection detected", user_id=user_id, course_id=course_id, message=message
            )
            raise PromptInjectionException(
                "Potential prompt injection detected. If you believe this is a mistake, please contact support."
            )

        # Verify course ownership
        course = await self.course_repo.get_by_id_and_user(course_id, user_id)
        if not course:
            raise ValueError("Course not found")

        # logger.debug(f"Tokens: {self.llm.get_num_tokens_from_messages([HumanMessage(content=message)])}")
        # Retrieve relevant documents
        retriever = self.vector_store.as_retriever(k=5, filter={"course_id": course_id})
        # retriever = self.vector_store.as_retriever(
        #     search_type="similarity_score_threshold",
        #     search_kwargs={"k": 5, "filter": {"course_id": course_id}, "score_threshold": 0.7},
        # )

        retriever_tool = create_retriever_tool(
            retriever,
            "search_knowledge_base",
            "Searches and returns excerpts from study notes for the user.",
        )

        system_prompt = get_system_prompt(course)

        prompt = ChatPromptTemplate(
            [
                ("system", system_prompt),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{question}"),
                ("placeholder", "{agent_scratchpad}"),
            ]
        )

        study_notes_query_tool = create_study_notes_inventory_tool(self.document_repo)
        # study_notes_query_tool = StudyNoteQueryTool(self.document_repo)
        # tools = [retriever_tool, study_notes_inventory_tool]
        tools = [retriever_tool, study_notes_query_tool]
        # message_history = ChatMessageHistory()
        agent = create_tool_calling_agent(self.llm, tools, prompt)
        agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

        agent_with_history = RunnableWithMessageHistory(
            agent_executor,
            lambda session_id: get_chat_history(session_id),
            input_messages_key="question",
            history_messages_key="chat_history",
        )

        model_name = getattr(self.llm, "model", getattr(self.llm, "model_name", "unknown"))

        callback = TokenUsageCallback()

        session_id = f"{user_id}:{course_id}"
        start_time = time()

        with trace_ai_operation(
            "ai.agent.run",
            {
                "user_id": user_id,
                "course_id": course_id,
                "model": model_name,
            },
        ) as span:
            resp = await agent_with_history.ainvoke(
                {"question": processed_message},
                verbose=True,
                config={"configurable": {"session_id": session_id}, "callbacks": [callback]},
            )

            token_usage = callback.usage
            add_llm_span_attributes(
                span,
                model=model_name,
                input_tokens=token_usage.input_tokens,
                output_tokens=token_usage.output_tokens,
            )
        duration_ms = (time() - start_time) * 1000

        record_ai_request(
            model=model_name,
            duration_ms=duration_ms,
            user_plan="free",
            total_tokens=callback.usage.compute_total_tokens(),
            has_tool_use=len(tools) > 0,
        )

        background_tasks.add_task(
            self.track_token_usage, user_id, course_id, session_id, model_name, callback.usage
        )

        logger.debug(resp)

        return resp["output"]
        # return await agent1.ainvoke(message, verbose=True, config={"configurable": {"session_id": session_id}})
