from fastapi import APIRouter
from pydantic import BaseModel


router = APIRouter(prefix="/educational_levels")


class EducationalLevel(BaseModel):
    id: str
    name: str


@router.get("", summary="Get educational levels", response_model=list[EducationalLevel])
async def get_educational_levels():
    levels = [
        EducationalLevel(id="9c62e688-3553-4787-a0fc-249b04588efd", name="Primary"),
        EducationalLevel(id="a37ca570-4de7-4e46-9f72-062ac0b66594", name="Secondary"),
        EducationalLevel(id="3d9b201e-e198-43b9-bc0d-64e832354f74", name="Undergraduate"),
        EducationalLevel(id="66d4586c-b047-4d59-a617-7cf7dc012260", name="Graduate"),
        EducationalLevel(id="c14ccb31-895f-46d1-8345-90252c64b86e", name="General"),
    ]

    return levels
