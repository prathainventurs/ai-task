import os
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from zoneinfo import ZoneInfo

from backend.models.schemas import Slot, AppointmentType

TZ = ZoneInfo(os.getenv("TIMEZONE", "Asia/Kolkata"))
CLINIC_START_HOUR = int(os.getenv("CLINIC_START_HOUR", 9))
CLINIC_END_HOUR = int(os.getenv("CLINIC_END_HOUR", 17))
SLOT_GRANULARITY_MIN = int(os.getenv("SLOT_GRANULARITY_MIN", 15))

DURATIONS: Dict[AppointmentType, int] = {
    "consultation": 30,
    "followup": 15,
    "physical": 45,
    "specialist": 60,
}
BOOKINGS: Dict[str, List[Tuple[datetime, datetime, str, str]]] = {}

def _iter_slots_for_day(date_str: str, appt_type: AppointmentType) -> List[Slot]:
    """Generate clinic-timezone slots for the day, respecting duration & granularity."""
    dur = DURATIONS[appt_type]
    date_start = datetime.fromisoformat(f"{date_str}T00:00").replace(tzinfo=TZ)
    day_start = date_start.replace(hour=CLINIC_START_HOUR, minute=0, second=0, microsecond=0)
    day_end = date_start.replace(hour=CLINIC_END_HOUR, minute=0, second=0, microsecond=0)

    slots: List[Slot] = []
    cursor = day_start
    step = timedelta(minutes=SLOT_GRANULARITY_MIN)
    while cursor + timedelta(minutes=dur) <= day_end:
        slot_end = cursor + timedelta(minutes=dur)
        slots.append(Slot(
            start_time=cursor.strftime("%Y-%m-%dT%H:%M"),
            end_time=slot_end.strftime("%Y-%m-%dT%H:%M"),
            available=True
        ))
        cursor += step
    return slots

def _overlaps(a_start: datetime, a_end: datetime, b_start: datetime, b_end: datetime) -> bool:
    return max(a_start, b_start) < min(a_end, b_end)

def _existing_for_date(date_str: str) -> List[Tuple[datetime, datetime, str, str]]:
    return BOOKINGS.get(date_str, [])

def _mark_conflicts(date_str: str, slots: List[Slot]) -> List[Slot]:
    existing = _existing_for_date(date_str)
    out: List[Slot] = []
    for s in slots:
        s_start = datetime.fromisoformat(s.start_time).replace(tzinfo=TZ)
        s_end = datetime.fromisoformat(s.end_time).replace(tzinfo=TZ)
        free = True
        for (b_start, b_end, _, _) in existing:
            if _overlaps(s_start, s_end, b_start, b_end):
                free = False
                break
        out.append(Slot(start_time=s.start_time, end_time=s.end_time, available=free))
    return out

def available_slots(date_str: str, appt_type: AppointmentType) -> List[Slot]:
    gen = _iter_slots_for_day(date_str, appt_type)
    return _mark_conflicts(date_str, gen)

def book(date_str: str, appt_type: AppointmentType, start_hhmm: str) -> Tuple[bool, str, str, datetime, datetime]:
    dur = DURATIONS[appt_type]
    start_dt = datetime.fromisoformat(f"{date_str}T{start_hhmm}").replace(tzinfo=TZ)
    end_dt = start_dt + timedelta(minutes=dur)

    existing = _existing_for_date(date_str)
    for (b_start, b_end, _, _) in existing:
        if _overlaps(start_dt, end_dt, b_start, b_end):
            return False, "", "", start_dt, end_dt

    booking_id = str(uuid.uuid4())
    confirmation_code = uuid.uuid4().hex[:8].upper()
    BOOKINGS.setdefault(date_str, []).append((start_dt, end_dt, appt_type, booking_id))
    return True, booking_id, confirmation_code, start_dt, end_dt
