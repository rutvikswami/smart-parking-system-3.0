from ultralytics import YOLO
import cv2
import json
from supabase import create_client, Client
from datetime import datetime

url = "https://nssfqxnpzaswgbealess.supabase.co"
key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5zc2ZxeG5wemFzd2diZWFsZXNzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTU3NjEzNTksImV4cCI6MjA3MTMzNzM1OX0.nvVSGaqLn3uQI_M3P60vlENGnvu0RwV6lMjh76LE5lo"

supabase: Client = create_client(url, key)


model = YOLO('yolov8n.pt')  # or yolov8s.pt for better accuracy

def detect_vehicles(image_path, save_json='slots.json'):
    img = cv2.imread(image_path)
    if img is None:
        print("Error loading image")
        return

    results = model(img)[0]
    slots = []
    slot_index = 1  

    for det in results.boxes.data.cpu().numpy():
        x1, y1, x2, y2, score, class_id = det
        class_id = int(class_id)
        if class_id in [2, 5, 7]:  # Car, Bus, Truck (COCO)
            slot = {
                'x1': int(x1),
                'y1': int(y1),
                'x2': int(x2),
                'y2': int(y2),
                'class': class_id,
                'slot' : slot_index,
                'score': float(score)
            }
            slots.append(slot)

            # Insert into Supabase
            supabase.table("parking_slots").upsert({
                "slot_number": f"slot_{slot_index}",
                "status": "available",  # Default detected as occupied
                "location": "cmrit",
                "floor": 1
            }, on_conflict="slot_number").execute()


            slot_index += 1

            # Draw rectangle for visualization
            cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0,255,0), 2)

    # Save slots to local JSON (unchanged)
    with open(save_json, 'w') as f:
        json.dump(slots, f, indent=2)

    # Show image with slot boxes
    cv2.imshow('Detected Slots', img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    detect_vehicles('reference.png')
