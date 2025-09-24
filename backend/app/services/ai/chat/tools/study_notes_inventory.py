import json
from datetime import datetime
from typing import Annotated

from langchain_core.tools import tool, ToolException
from loguru import logger
from pydantic import BaseModel, Field

from app.repositories import DocumentRepository


class InventoryInput(BaseModel):
    course_id: str = Field(description="The ID of the course.")


def create_study_notes_inventory_tool(repo: DocumentRepository):
    @tool
    async def study_notes_inventory(course_id: Annotated[str, "The ID of the course."]):
        """This tool answers questions about study notes a user has uploaded for a specific course.
        Returns JSON with keys: study_notes(list), retrieved_at (ISO String), ttl_seconds(int)
        """
        logger.info(f"[Async] Querying study notes for course '{course_id}'")
        try:
            docs = await repo.get_by_course_id(course_id)
            logger.debug(f"Found {len(docs)} study notes")

            return json.dumps(
                {
                    "study_notes": [
                        {
                            "name": doc.original_filename,
                            "size_bytes": doc.file_size,
                            "uploaded_at": doc.created_at.isoformat(),
                        }
                        for doc in docs
                    ],
                    "retrieved_at": datetime.now().isoformat(),
                    "ttl_seconds": 10,
                },
                indent=2,
            )
        except Exception as e:
            raise ToolException(f"Error querying study notes: {e}")

    return study_notes_inventory
