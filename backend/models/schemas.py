from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import List, Literal, Optional

AppointmentType = Literal["consultation", "followup", "physical", "specialist"]

class Slot(BaseModel):
    start_time: str
    end_time: str
    available: bool = True

class AvailabilityResponse(BaseModel):
    date: str    
    appointment_type: AppointmentType
    slots: List[Slot]
    message: Optional[str] = None

class Patient(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    phone: str = Field(..., min_length=7)

class BookingRequest(BaseModel):
    appointment_type: AppointmentType
    date: str        
    start_time: str       
    patient: Patient
    reason: str

class BookingResponse(BaseModel):
    booking_id: str
    status: Literal["confirmed", "failed", "pending"] = "confirmed"
    confirmation_code: str
    details: dict

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None

class Settings(BaseModel):
    model_config = ConfigDict(extra="ignore")
