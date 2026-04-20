import cv2
import yaml
import os
import time
import math
import numpy as np
from ultralytics import YOLO

def main():
    # Load class names from data.yaml
    yaml_path = os.path.join(os.path.dirname(__file__), 'data.yaml')
    if not os.path.exists(yaml_path):
        raise FileNotFoundError("data.yaml not found.")

    with open(yaml_path, 'r') as f:
        data = yaml.safe_load(f)
    class_names = data['names']

    # Load YOLO model
    model_path = os.path.join(os.path.dirname(__file__), 'best.pt')
    if not os.path.exists(model_path):
        raise FileNotFoundError("Trained model file 'best.pt' not found.")

    model = YOLO(model_path)
    print(f"Model loaded successfully. Using device: {model.device}")
    model.info()

    # Open video file
    video_path = os.path.join(os.path.dirname(__file__), 'video.mp4')
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Could not open video file: {video_path}")
        return

    print("Press 'q' to quit.")

    while True:
        start_time = time.time()
        ret, frame = cap.read()
        if not ret:
            print("End of video or failed to grab frame.")
            break

        frame = cv2.resize(frame, (640, 480))

        results = model(frame)

        for result in results:
            if result.boxes is not None:
                for box in result.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    label = class_names[cls_id] if cls_id < len(class_names) else str(cls_id)

                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

                    # Blade Direction Detection
                    roi = frame[y1:y2, x1:x2]
                    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                    edges = cv2.Canny(gray, 50, 150, apertureSize=3)

                    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=50,
                                            minLineLength=(x2 - x1) // 2, maxLineGap=20)

                    if lines is not None:
                        # Bounding box center
                        cx_box = (x2 - x1) // 2
                        cy_box = (y2 - y1) // 2

                        # Find line closest to the center of the ROI
                        def center_distance(line):
                            x3, y3, x4, y4 = line[0]
                            mx = (x3 + x4) / 2
                            my = (y3 + y4) / 2
                            return math.hypot(mx - cx_box, my - cy_box)

                        # Prioritize both center closeness and line length
                        best_line = min(lines, key=lambda l: center_distance(l) - 0.001 * np.hypot(l[0][2]-l[0][0], l[0][3]-l[0][1]))

                        x3, y3, x4, y4 = best_line[0]

                        # Convert to global frame coordinates
                        pt1 = (x1 + x3, y1 + y3)
                        pt2 = (x1 + x4, y1 + y4)

                        cv2.line(frame, pt1, pt2, (0, 0, 255), 2)

                        # Calculate angle
                        dx, dy = x4 - x3, y4 - y3
                        angle = math.degrees(math.atan2(-dy, dx))
                        cv2.putText(frame, f"Angle: {angle:.1f}°", (x1, y2 + 20),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

        # Show FPS
        fps = 1.0 / (time.time() - start_time)
        cv2.putText(frame, f"FPS: {fps:.2f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

        cv2.imshow("Blade Center Line Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
