import asyncio
from typing import override

from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_core.callbacks import (
    AsyncCallbackManagerForRetrieverRun,
    CallbackManagerForRetrieverRun,
)
from langchain_core.stores import BaseStore

from rank_bm25 import BM25Okapi
from loguru import logger

from app.repositories import DocumentRepository
from .bm25_cache import BM25Cache


def _sync_to_async(coro):
    """Checks for a running loop and runs the coroutine accordingly."""
    try:
        loop = asyncio.get_running_loop()
        return loop.run_until_complete(coro)
    except RuntimeError:  # No event loop is running
        return asyncio.run(coro)


class BM25Retriever(BaseRetriever):
    # user_id: str
    course_id: str
    k: int = 20
    store: BaseStore[str, bytes]
    document_repo: DocumentRepository
    _bm25: BM25Okapi | None = None
    _docs: list[Document] | None = None

    def tokenize(self, text: str) -> list[str]:
        # TODO: Implement tokenization using NLTK or other library
        # from nltk.tokenize import word_tokenize

        # def preprocess_func(text: str):
        #     tokens = word_tokenize(text.lower())
        #     print("*" * 80)
        #     print(tokens)
        #     return tokens

        return text.lower().split()

    async def _lazy_init(self) -> None:
        if self._bm25 is not None:
            return

        documents = await self.document_repo.get_by_course_id(self.course_id)

        docs: list[Document] = []
        for doc in documents:
            d = await BM25Cache.load_child_chunks(store=self.store, doc_id=doc.id)
            if d:
                docs.extend(d)

        # print("=" * 80)
        # print("BM25 Retrieval")
        # print(docs)
        # docs = await BM25Cache.load_child_chunks(store=self.store, doc_id="xxxx")
        if not docs:
            self._docs = []
            self._bm25 = None
            return

        self._docs = docs
        tokenized_corpus = [doc.page_content.lower().split() for doc in docs]
        self._bm25 = BM25Okapi(tokenized_corpus)

        # Optional: extend TTL on access
        # await BM25Cache.extend_ttl(self.user_id, self.course_id)

    @override
    async def _aget_relevant_documents(
        self, query: str, *, run_manager: AsyncCallbackManagerForRetrieverRun
    ) -> list[Document]:
        logger.debug(f"BM25 query: {query}")
        await self._lazy_init()

        if not self._bm25 or not self._docs:
            return []

        tokenized_query = query.lower().split()
        scores = self._bm25.get_scores(tokenized_query)

        logger.debug(tokenized_query)
        logger.info(f"BM25 scores: {scores}")

        import numpy as np

        top_indices = np.argsort(scores)[::-1][: self.k]

        return [self._docs[i] for i in top_indices if scores[i] > 0]

    @override
    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        return _sync_to_async(self._aget_relevant_documents(query, run_manager=None))
