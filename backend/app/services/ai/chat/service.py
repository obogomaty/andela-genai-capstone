from typing import final
from time import time
import textwrap

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain.agents import (
    create_tool_calling_agent,
    AgentExecutor,
)
from langchain.tools.retriever import create_retriever_tool
from langchain_core.tools import BaseTool
from langchain_core.stores import BaseStore

# from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever

from fastapi import BackgroundTasks

from loguru import logger
from app.config import AppSettings
from app.utils import clean_input
from app.enums import ChatPersona
from app.models import Course, ChatThread
from app.repositories import (
    CourseRepository,
    DocumentRepository,
    AITokenTrackerRepository,
    ChatThreadRepository,
    LearningActivityRepository,
)
from app.services import DocumentService, SubscriptionService
from app.services.ai.common import get_vector_store
from app.services.ai.chat.tools import create_study_notes_inventory_tool
from app.services.ai.utils import TokenUsageCallback, TokenUsageTrackerMixin
from app.services.ai.prompt_injection_firewall import PromptInjectionFirewall
from app.services.ai.exceptions import PromptInjectionException
from app.utils import generate_uuid
from app.services.ai.search import BM25Retriever, HybridParentRetriever
from app.services.moderation import ContentModerationService
from app.schemas.chat import ChatRequest

from .prompts import get_system_prompt
from .history import get_chat_history
from .tools import create_flashcard_tool

from app.telemetry.metrics import record_ai_request
from app.telemetry.tracing import trace_ai_operation, add_llm_span_attributes


@final
class ChatService(TokenUsageTrackerMixin):
    def __init__(
        self,
        *,
        settings: AppSettings,
        chat_model: BaseChatModel,
        course_repo: CourseRepository,
        document_repo: DocumentRepository,
        chat_thread_repo: ChatThreadRepository,
        learning_activity_repo: LearningActivityRepository,
        document_service: DocumentService,
        moderation_service: ContentModerationService,
        token_tracker_repo: AITokenTrackerRepository,
        prompt_injection_firewall: PromptInjectionFirewall,
        kv_store: BaseStore[str, bytes],
        subscription_service: SubscriptionService,
    ):
        self.settings = settings
        self.course_repo = course_repo
        self.document_repo = document_repo
        self.thread_repo = chat_thread_repo
        self.learning_activity_repo = learning_activity_repo
        self.document_service = document_service
        self.moderation_service = moderation_service
        self.token_tracker_repo = token_tracker_repo
        self.llm = chat_model
        self.vector_store = get_vector_store(settings)
        self.prompt_injection_firewall = prompt_injection_firewall
        self.kv_store = kv_store
        self.subscription_service = subscription_service

    async def chat(
        self,
        *,
        user_id: str,
        course_id: str,
        request: ChatRequest,
        background_tasks: BackgroundTasks,
    ) -> tuple[str, str]:
        """Chat with course documents using RAG"""
        await self.subscription_service.validate_tokens_quota(request._user)
        # Verify course ownership
        course = await self.course_repo.get_by_id_and_user(course_id, user_id)
        if not course:
            raise ValueError("Course not found")

        processed_message = self.sanitize_input(user_id, course_id, request.message)
        thread_id = await self.get_thread_id(user_id, course_id, request)
        if not await self.moderation_service.moderate_content(processed_message, user_id):
            return (
                thread_id,
                "Sorry, your question has been flagged. However, I can help you with your studies.",
            )

        prompt = self.build_prompt(user_id, course, request.persona)
        tools = await self.build_tools(course_id)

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
                config={"configurable": {"session_id": thread_id}, "callbacks": [callback]},
            )

            token_usage = callback.usage
            add_llm_span_attributes(
                span,
                model=model_name,
                input_tokens=token_usage.input_tokens,
                output_tokens=token_usage.output_tokens,
            )
            await self.subscription_service.update_tokens_used(
                request.user.id, token_usage.compute_total_tokens()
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

        return thread_id, resp["output"]

    async def get_thread_id(self, user_id: str, course_id: str, request: ChatRequest) -> str:
        thread_id = request.thread_id
        is_new_thread = not thread_id
        if is_new_thread:
            thread_id = generate_uuid()
            logger.info("Creating new thread", thread_id=thread_id)
            thread = ChatThread(
                id=thread_id,
                user_id=user_id,
                course_id=course_id,
                title=textwrap.shorten(request.message, width=50, placeholder="..."),
                persona=request.persona,
            )

            await self.thread_repo.create(thread)
            request.thread_id = thread_id

        return thread_id

    def sanitize_input(self, user_id: str, course_id: str, message: str) -> str:
        processed_message = clean_input(message)
        is_safe = self.prompt_injection_firewall.check(processed_message)
        if not is_safe:
            logger.warning(
                "Prompt injection detected", user_id=user_id, course_id=course_id, message=message
            )
            raise PromptInjectionException(
                "Potential prompt injection detected. If you believe this is a mistake, please contact support."
            )

        return processed_message

    def build_prompt(
        self, user_id: str, course: Course, persona: ChatPersona
    ) -> ChatPromptTemplate:
        system_prompt = get_system_prompt(user_id, course, persona)

        prompt = ChatPromptTemplate(
            [
                ("system", system_prompt),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{question}"),
                ("placeholder", "{agent_scratchpad}"),
            ]
        )

        return prompt

    async def build_tools(self, course_id: str) -> list[BaseTool]:
        bm25_retriever = BM25Retriever(
            store=self.kv_store,
            document_repo=self.document_repo,
            course_id=course_id,
            k=10,
        )

        dense_retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 10, "filter": {"course_id": course_id}},
        )

        ensemble_retriever = EnsembleRetriever(
            retrievers=[bm25_retriever, dense_retriever],
            weights=[0.5, 0.5],
        )

        parent_retriever = HybridParentRetriever(
            hybrid_retriever=ensemble_retriever,
            doc_store=self.kv_store,
            k=5,
        )

        retriever_tool = create_retriever_tool(
            parent_retriever,
            "search_knowledge_base",
            "Searches and returns excerpts from study notes for the user.",
        )

        study_notes_query_tool = create_study_notes_inventory_tool(self.document_repo)
        flashcard_tool = create_flashcard_tool(self.learning_activity_repo)

        return [retriever_tool, study_notes_query_tool, flashcard_tool]
