from fastapi import APIRouter, HTTPException, Query
from app.services.nutrition_service import nutrition_service

router = APIRouter(
    prefix="/api/nutrition",
    tags=["Personalized Nutrition"],
)


@router.get("/foods")
def search_foods(
    q: str = Query("", description="Nama makanan"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    return nutrition_service.search_foods(
        query=q,
        limit=limit,
        offset=offset,
    )


@router.get("/foods/{fdc_id}")
def get_food(fdc_id: int):
    food = nutrition_service.get_food_by_id(fdc_id)

    if not food:
        raise HTTPException(
            status_code=404,
            detail=f"Food with FDC ID {fdc_id} not found",
        )

    return food


@router.get("/foods/{fdc_id}/nutrients")
def get_food_nutrients(fdc_id: int):
    result = nutrition_service.get_food_nutrients(fdc_id)

    if not result:
        raise HTTPException(
            status_code=404,
            detail=f"Food with FDC ID {fdc_id} not found",
        )

    return result


@router.get("/foods/{fdc_id}/portions")
def get_food_portions(fdc_id: int):
    result = nutrition_service.get_food_portions(fdc_id)

    if not result:
        raise HTTPException(
            status_code=404,
            detail=f"Food with FDC ID {fdc_id} not found",
        )

    return result