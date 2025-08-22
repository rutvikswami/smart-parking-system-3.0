from supabase import create_client, Client
from datetime import datetime
url = "https://nssfqxnpzaswgbealess.supabase.co"
key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5zc2ZxeG5wemFzd2diZWFsZXNzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTU3NjEzNTksImV4cCI6MjA3MTMzNzM1OX0.nvVSGaqLn3uQI_M3P60vlENGnvu0RwV6lMjh76LE5lo"
slot_number = "slot-655"
supabase: Client = create_client(url, key)
response = supabase.table("parking_slots").update({
    "status": "occupied"
}).eq("slot_number", slot_number).execute()
print("Insert response:", response)