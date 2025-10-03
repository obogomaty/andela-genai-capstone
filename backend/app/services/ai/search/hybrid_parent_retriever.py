from typing import override
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.stores import BaseStore

from loguru import logger


class HybridParentRetriever(BaseRetriever):
    """Retriever that does hybrid search on child chunks, then returns unique parent documents."""

    hybrid_retriever: BaseRetriever  # Your BM25 + vector ensemble
    doc_store: BaseStore[str, bytes]

    @override
    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        # 1. Get child chunks from hybrid search
        child_docs = self.hybrid_retriever.invoke(query)

        # 2. Deduplicate by parent_id
        parent_ids: set[str] = set()
        for doc in child_docs:
            parent_id = doc.metadata.get("parent_id")
            if parent_id:
                parent_ids.add(parent_id)

        logger.debug(f"Found {len(parent_ids)} unique parent IDs: {parent_ids}")

        if not parent_ids:
            return []

        # 3. Fetch unique parent documents
        parent_contents = self.doc_store.mget(list(parent_ids))
        parent_docs: list[Document] = []
        for i, content in enumerate(parent_contents):
            if content:
                parent_docs.append(
                    Document(page_content=str(content), metadata={"parent_id": list(parent_ids)[i]})
                )

        return parent_docs
