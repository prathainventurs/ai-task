#!/bin/bash

API_URL="http://localhost:8888/api/calendly"

echo "=== 1) Checking availability ==="
curl -X GET "$API_URL/availability?date=2025-11-20&appointment_type=consultation&limit=5"
echo -e "\n\n"
echo "=== 2) Booking a slot (10:00) ==="
curl -X POST "$API_URL/book" \
  -H "Content-Type: application/json" \
  -d '{
        "appointment_type": "consultation",
        "date": "2025-11-20",
        "start_time": "10:00",
        "patient": {
          "name": "Test User",
          "email": "test@example.com",
          "phone": "+91-90000-11111"
        },
        "reason": "API Test Booking"
      }'
echo -e "\n\n"
