"""Customer profile endpoints (older router)."""

from fastapi import APIRouter, HTTPException, Request

from app.services import customer_service

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("/{customer_ref}")
def get_customer(customer_ref):
    try:
        return customer_service.get_profile(customer_ref)
    except customer_service.CustomerNotFound:
        raise HTTPException(status_code=404, detail="customer not found")


@router.post("/{customer_ref}/preferences")
async def update_preferences(customer_ref, request: Request):
    data = await request.json()
    try:
        return customer_service.update_preferences(customer_ref, data)
    except customer_service.CustomerNotFound:
        raise HTTPException(status_code=404, detail="customer not found")
