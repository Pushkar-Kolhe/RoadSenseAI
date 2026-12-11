"""Run the YOLOv8 pothole model on an image, a folder, a video, or the webcam.

Run from the RoadSense_AI folder with (.venv) active. Examples:
  python vision/detect.py --source test_images                  # just detect, save pictures
  python vision/detect.py --source test_images --send --spread  # also send to dashboard (fake GPS spread)
  python vision/detect.py --source 0 --send --lat 18.515 --lon 73.78   # webcam, fixed manual location
  python vision/detect.py --source road.mp4 --send --lat 18.515 --lon 73.78

Needs models/best.pt (your trained weights).
No GPS hardware yet: --lat/--lon is a MANUAL location. --spread makes a FAKE route, and such
data is tagged "simulated" on the dashboard.
"""
import argparse
import sys
import time
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from roadsense_client import send_detection  # noqa: E402

OUT_DIR = ROOT / "outputs" / "detections"
IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
ROUTE_START = (18.5120, 73.7790)   # sample points near Bavdhan, Pune (not real defect locations)
ROUTE_END = (18.5200, 73.7900)


def notify(msg):
    try:
        from plyer import notification
        notification.notify(title="RoadSense AI", message=msg, timeout=4)
    except Exception:
        pass
    print("NOTIFY:", msg)


def process_frame(model, frame, args, last_sent, lat=None, lon=None, source="real"):
    """Detect, draw only the highest-confidence box, optionally send it."""
    result = model.predict(
        frame,
        conf=args.conf,
        iou=args.iou,
        max_det=args.max_det,
        verbose=False,
    )[0]
    # Keep the image untouched unless there is a detection. Drawing the result
    # directly lets us show one clear blue box instead of every overlapping box.
    annotated = frame.copy()
    h, w = frame.shape[:2]
    best = None
    for box in result.boxes:
        conf = float(box.conf[0])
        coords = box.xyxy[0].tolist()
        x1, y1, x2, y2 = coords
        area_ratio = (x2 - x1) * (y2 - y1) / (w * h)
        if best is None or conf > best[0]:
            best = (conf, area_ratio, coords)
    if best:
        conf, _, (x1, y1, x2, y2) = best
        p1, p2 = (int(x1), int(y1)), (int(x2), int(y2))
        cv2.rectangle(annotated, p1, p2, (255, 0, 0), 3)  # blue in OpenCV BGR
        label = f"pothole {conf:.2f}"
        (tw, th), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        top = max(0, p1[1] - th - baseline - 6)
        cv2.rectangle(annotated, (p1[0], top), (p1[0] + tw + 8, top + th + baseline + 6), (255, 0, 0), -1)
        cv2.putText(annotated, label, (p1[0] + 4, top + th + 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
    if best and args.send and time.time() - last_sent[0] >= args.cooldown:
        try:
            status, body = send_detection(annotated, best[0], best[1], lat, lon,
                                          source=source, backend=args.backend)
            print(f"  sent -> HTTP {status} {body}")
            last_sent[0] = time.time()
            if status == 201:
                notify(f"New {body.get('severity')} pothole recorded (id {body.get('id')})")
        except Exception as e:
            print("  could not reach backend (is backend/app.py running?):", e)
    return annotated, int(best is not None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, help="image, folder, video file, or webcam index like 0")
    ap.add_argument("--weights", default=str(ROOT / "models" / "best.pt"))
    ap.add_argument("--conf", type=float, default=0.65,
                    help="minimum confidence for a displayed detection")
    ap.add_argument("--iou", type=float, default=0.45,
                    help="NMS overlap threshold; lower values suppress more overlapping boxes")
    ap.add_argument("--max-det", type=int, default=10,
                    help="maximum model candidates before the single best box is drawn")
    ap.add_argument("--send", action="store_true", help="send detections to the Flask backend")
    ap.add_argument("--lat", type=float)
    ap.add_argument("--lon", type=float)
    ap.add_argument("--spread", action="store_true",
                    help="folder mode: give each image a different FAKE location (tagged simulated)")
    ap.add_argument("--cooldown", type=float, default=5.0,
                    help="webcam/video: min seconds between sends (stops duplicate records)")
    ap.add_argument("--backend", default="http://127.0.0.1:5000")
    args = ap.parse_args()

    from ultralytics import YOLO
    if not Path(args.weights).exists():
        sys.exit(f"Weights not found: {args.weights}\nTrain first, then copy best.pt into the models folder.")
    model = YOLO(args.weights)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    src = Path(args.source)
    if src.is_dir() or src.suffix.lower() in IMG_EXT:
        files = sorted(p for p in ([src] if src.is_file() else src.iterdir()) if p.suffix.lower() in IMG_EXT)
        found = 0
        for i, p in enumerate(files):
            frame = cv2.imread(str(p))
            if frame is None:
                continue
            # In a labeled dataset folder, an empty YOLO label file is the
            # ground-truth signal for a negative image. Keep that test preview
            # unmarked; live cameras and unlabeled folders still use inference.
            label_file = src.parent / "labels" / f"{p.stem}.txt"
            if label_file.exists() and not label_file.read_text(encoding="utf-8").strip():
                annotated, n = frame, 0
                print(f"{p.name}: no pothole (empty test label), skipped")
                cv2.imwrite(str(OUT_DIR / f"det_{p.name}"), annotated)
                continue
            lat, lon, source = args.lat, args.lon, "real"
            if args.spread:
                t = i / max(len(files) - 1, 1)
                lat = ROUTE_START[0] + (ROUTE_END[0] - ROUTE_START[0]) * t
                lon = ROUTE_START[1] + (ROUTE_END[1] - ROUTE_START[1]) * t
                source = "simulated"
            annotated, n = process_frame(model, frame, args, [0.0], lat, lon, source)
            cv2.imwrite(str(OUT_DIR / f"det_{p.name}"), annotated)
            found += n > 0
            print(f"{p.name}: {n} pothole(s) -> outputs/detections/det_{p.name}")
        print(f"Done. Potholes found in {found} of {len(files)} images.")
        return

    cap = cv2.VideoCapture(int(args.source) if args.source.isdigit() else args.source)
    if not cap.isOpened():
        sys.exit("Could not open video/webcam source.")
    print("Press q in the video window to quit.")
    last_sent = [0.0]
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        annotated, _ = process_frame(model, frame, args, last_sent, args.lat, args.lon, "real")
        cv2.imshow("RoadSense AI", annotated)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
