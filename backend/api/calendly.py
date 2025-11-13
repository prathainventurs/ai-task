from fastapi import APIRouter, Query
from fastapi import HTTPException
from backend.models.schemas import (
    AppointmentType, AvailabilityResponse, Slot,
    BookingRequest, BookingResponse, ErrorResponse
)
from backend.services.scheduler import available_slots, book

router = APIRouter(prefix="/calendly", tags=["Calendly (mock)"])

@router.get("/availability", response_model=AvailabilityResponse)
def get_availability(
    date: str = Query(..., description="YYYY-MM-DD"),
    appointment_type: AppointmentType = Query(..., description="consultation|followup|physical|specialist"),
    limit: int = Query(8, ge=1, le=50, description="Max slots to return")
):
    slots = available_slots(date, appointment_type)
    available_only = [s for s in slots if s.available]
    message = None
    if not available_only:
        message = "No availability for the selected date and appointment type."
    return AvailabilityResponse(
        date=date,
        appointment_type=appointment_type,
        slots=available_only[:limit],
        message=message
    )

@router.post("/book", response_model=BookingResponse, responses={400: {"model": ErrorResponse}})
def post_book(payload: BookingRequest):
    ok, booking_id, code, start_dt, end_dt = book(
        payload.date, payload.appointment_type, payload.start_time
    )
    if not ok:
        raise HTTPException(
            status_code=400,
            detail=f"Selected slot {payload.date}T{payload.start_time} is no longer available."
        )
    return BookingResponse(
        booking_id=booking_id,
        status="confirmed",
        confirmation_code=code,
        details={
            "appointment_type": payload.appointment_type,
            "start_time": start_dt.strftime("%Y-%m-%dT%H:%M"),
            "end_time": end_dt.strftime("%Y-%m-%dT%H:%M"),
            "patient": {
                "name": payload.patient.name,
                "email": payload.patient.email,
                "phone": payload.patient.phone,
            },
            "reason": payload.reason
        }
    )
