import cv2
import argparse
from ultralytics import YOLO
import csv
from datetime import datetime
import os

def apply_adaptive_equalization(image):
    yuv_image = cv2.cvtColor(image, cv2.COLOR_BGR2YUV)

    y, u, v = cv2.split(yuv_image)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    y_clahe = clahe.apply(y)

    yuv_clahe_image = cv2.merge([y_clahe, u, v])

    bgr_clahe_image = cv2.cvtColor(yuv_clahe_image, cv2.COLOR_YUV2BGR)

    return bgr_clahe_image

def main(model_path, video_source, output_csv):
    try:
        model = YOLO(model_path)
    except Exception as e:
        print(f"Error loading model: {e}")
        return

    cap = cv2.VideoCapture(video_source)
    if not cap.isOpened():
        print(f"Error: Couldn't open video stream at {video_source}")
        return

    file_exists = os.path.isfile(output_csv)
    with open(output_csv, 'a', newline='') as csvfile:
        csv_writer = csv.writer(csvfile)
        if not file_exists:
            csv_writer.writerow(['x coord', 'y coord', 'timestamp'])

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                print("Stream ended or failed to read frame.")
                break

            equalized_frame = apply_adaptive_equalization(frame)

            results = model.predict(equalized_frame, verbose=False)

            annotated_frame = results[0].plot()
            
            for r in results:
                for box in r.boxes:
                    if model.names[int(box.cls)] == 'person':
                        x1, y1, x2, y2 = box.xyxy[0]
                        
                        center_x = (x1 + x2) / 2
                        center_y = (y1 + y2) / 2
                        
                        timestamp = datetime.now()
                        
                        csv_writer.writerow([int(center_x), int(center_y), timestamp])
                        csvfile.flush() 

            cv2.imshow("Annotated Stream", annotated_frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="YOLO ig")
    parser.add_argument("model_path", type=str, help="path to model file")
    parser.add_argument("--video_source", type=str, default="/dev/video1", help="path to vid stream")
    parser.add_argument("--output_csv", type=str, default="data.csv", help="path to output csv")
    
    args = parser.parse_args()
    
    main(args.model_path, args.video_source, args.output_csv)
