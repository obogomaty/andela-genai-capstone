from typing import Annotated, TypeAlias

from fastapi import Query


UUID_Query_Param: TypeAlias = Annotated[str, Query(..., max_length=36)]
