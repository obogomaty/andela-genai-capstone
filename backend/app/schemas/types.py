from typing import Annotated, TypeAlias

from fastapi import Query, Path


UUID_Query_Param: TypeAlias = Annotated[str, Query(max_length=36)]
UUID_Path_Param: TypeAlias = Annotated[
    str,
    Path(
        min_length=36,
        max_length=36,
    ),
]

NumGeneratedItems: TypeAlias = Annotated[
    int,
    Query(description="Number of items to generate", ge=1, le=20, example=10),
]

OptionalDocumentIDs: TypeAlias = Annotated[
    list[str] | None,
    Query(description="Optional list of document IDs", max_length=10),
]
