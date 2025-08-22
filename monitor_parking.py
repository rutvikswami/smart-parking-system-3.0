from ultralytics import YOLO
import cv2
import json
import time
from supabase import create_client, Client

# Initialize Supabase Client
url = "https://nssfqxnpzaswgbealess.supabase.co"
key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5zc2ZxeG5wemFzd2diZWFsZXNzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTU3NjEzNTksImV4cCI6MjA3MTMzNzM1OX0.nvVSGaqLn3uQI_M3P60vlENGnvu0RwV6lMjh76LE5lo"

supabase: Client = create_client(url, key)

# Load YOLO model
model = YOLO('yolov8n.pt')  # or yolov8s.pt for higher accuracy

def box_iou(boxA, boxB):
    """Calculate IoU (Intersection over Union) between two bounding boxes."""
    try:
        xA = max(boxA[0], boxB[0])
        yA = max(boxA[1], boxB[1])
        xB = min(boxA[2], boxB[2])
        yB = min(boxA[3], boxB[3])

        interWidth = max(0, xB - xA)
        interHeight = max(0, yB - yA)
        interArea = interWidth * interHeight

        boxAArea = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
        boxBArea = (boxB[2] - boxB[0]) * (boxB[3] - boxB[1])

        unionArea = boxAArea + boxBArea - interArea
        return interArea / unionArea if unionArea > 0 else 0.0
    except:
        return 0.0

def monitor(video_path=None, iou_threshold=0.3, update_interval=5, slow_motion=1.0):
    if not video_path:
        print("Error: No video path provided.")
        return

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("Error opening video source")
        return

    # Load slot definitions
    try:
        with open('slots.json', 'r') as f:
            slots = json.load(f)
    except FileNotFoundError:
        print("Error: slots.json not found.")
        return

    # Initialize last_status as "unknown" to force first update
    last_status = {i: "unknown" for i in range(len(slots))}
    last_update_time = time.time()

    print("Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame)[0]
        detected_boxes = []

        for det in results.boxes.data.cpu().numpy():
            x1, y1, x2, y2, score, class_id = det
            class_id = int(class_id)
            if class_id in [2, 5, 7]:  # car, bus, truck
                detected_boxes.append([float(x1), float(y1), float(x2), float(y2)])

        # Check slot occupancy
        for i, slot in enumerate(slots):
            slot_box = [slot['x1'], slot['y1'], slot['x2'], slot['y2']]
            current_status = "occupied" if any(box_iou(slot_box, vbox) > iou_threshold for vbox in detected_boxes) else "available"

            # Only update if status changed
            if last_status[i] != current_status:
                last_status[i] = current_status

                # Update Supabase if interval passed
                if time.time() - last_update_time >= update_interval:
                    slot_number = f"slot_{i}"
                    response = supabase.table("parking_slots").upsert({
                        "slot_number": slot_number,
                        "status": current_status,
                        "location": "cmrit",
                        "floor": 1,
                        "updated_at": datetime.utcnow().isoformat()
                    }).execute()
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Slot {slot_number} updated to {current_status}: {response}")

        if time.time() - last_update_time >= update_interval:
            last_update_time = time.time()

        # Draw results on frame
        for i, slot in enumerate(slots):
            color = (0, 0, 255) if last_status[i] == "occupied" else (0, 255, 0)
            cv2.rectangle(frame, (int(slot['x1']), int(slot['y1'])), (int(slot['x2']), int(slot['y2'])), color, 2)
            cv2.putText(frame, f"Slot {i}", (int(slot['x1']), int(slot['y1']) - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        cv2.imshow('Parking Monitor', frame)

        # Slow down video if slow_motion < 1
        if slow_motion > 0:
            time.sleep(1 / slow_motion)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    monitor(video_path='parking_lot.mp4', update_interval=5, slow_motion=0.25)
