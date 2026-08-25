"""Webcam loop for the virtual conductor proof of concept."""

import argparse
from pathlib import Path
from threading import Lock
import time

import cv2
import mediapipe as mp

from gesture import ACTIVE_ZONE, GestureSample, GestureTracker
from media_control import SimulationController, WindowsController


MODEL_PATH = Path("models/gesture_recognizer.task")
WINDOW_NAME = "Virtual Conductor"


class LatestResult:
    """Share only the newest asynchronous MediaPipe result with the UI loop."""

    def __init__(self) -> None:
        self._lock = Lock()
        self._value = None

    def put(self, result, timestamp_ms: int) -> None:
        with self._lock:
            self._value = (result, timestamp_ms)

    def take(self):
        with self._lock:
            value = self._value
            self._value = None
            return value


def create_recognizer(model_path: Path, results: LatestResult):
    if not model_path.is_file():
        raise RuntimeError(f"MediaPipe model not found: {model_path}")

    options = mp.tasks.vision.GestureRecognizerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model_path.resolve())),
        running_mode=mp.tasks.vision.RunningMode.LIVE_STREAM,
        num_hands=2,
        min_hand_detection_confidence=0.5,
        min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5,
        result_callback=lambda result, _image, timestamp_ms: results.put(result, timestamp_ms),
    )
    return mp.tasks.vision.GestureRecognizer.create_from_options(options)


def representative_point(category: str, landmarks) -> tuple[float, float]:
    if category == "Victory":
        points = (landmarks[8], landmarks[12])
    elif category == "Pointing_Up":
        points = (landmarks[8],)
    else:
        points = tuple(landmarks[index] for index in (0, 5, 9, 13, 17))
    return (
        sum(point.x for point in points) / len(points),
        sum(point.y for point in points) / len(points),
    )


def process_result(result, timestamp_ms: int, tracker: GestureTracker):
    hand_count = len(result.hand_landmarks)
    if hand_count != 1:
        tracker.update(None)
        tracker.gesture = "No hand" if hand_count == 0 else "Multiple hands"
        return [], None

    landmarks = result.hand_landmarks[0]
    if not result.gestures or not result.gestures[0]:
        tracker.update(None)
        return landmarks, None

    category = result.gestures[0][0]
    x, y = representative_point(category.category_name, landmarks)
    action = tracker.update(
        GestureSample(category.category_name, category.score, x, y, timestamp_ms / 1000.0)
    )
    return landmarks, action


def draw_hand(frame, landmarks) -> None:
    if not landmarks:
        return
    mp.tasks.vision.drawing_utils.draw_landmarks(
        frame,
        landmarks,
        mp.tasks.vision.HandLandmarksConnections.HAND_CONNECTIONS,
        mp.tasks.vision.drawing_styles.get_default_hand_landmarks_style(),
        mp.tasks.vision.drawing_styles.get_default_hand_connections_style(),
    )


def draw_overlay(frame, tracker: GestureTracker, state, last_action: str, mode: str) -> None:
    height, width = frame.shape[:2]
    left, top, right, bottom = ACTIVE_ZONE
    cv2.rectangle(
        frame,
        (int(left * width), int(top * height)),
        (int(right * width), int(bottom * height)),
        (80, 220, 80),
        2,
    )
    lines = [
        f"Mode: {mode}",
        f"Gesture: {tracker.gesture}",
        f"Direction: {tracker.direction}",
        f"Action: {last_action}",
        f"Volume: {state.volume}%",
        f"Sound: {'Muted' if state.muted else 'Active'}",
        f"Playback: {state.playback}",
        "Exit: Esc or Q",
    ]
    for index, text in enumerate(lines):
        y = 28 + index * 25
        cv2.putText(frame, text, (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (20, 20, 20), 4)
        cv2.putText(frame, text, (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 1)


def parse_args():
    parser = argparse.ArgumentParser(description="Control Windows media with hand gestures")
    parser.add_argument("--model", type=Path, default=MODEL_PATH)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--simulate", action="store_true", help="show actions without changing Windows")
    parser.add_argument("--enable-tracks", action="store_true", help="enable optional track swipes")
    return parser.parse_args()


def run(args) -> int:
    capture = None
    recognizer = None
    try:
        controller = SimulationController() if args.simulate else WindowsController()
        results = LatestResult()
        recognizer = create_recognizer(args.model, results)
        capture = cv2.VideoCapture(args.camera)
        if not capture.isOpened():
            raise RuntimeError(f"Camera {args.camera} is unavailable or permission was denied")

        tracker = GestureTracker(enable_tracks=args.enable_tracks)
        landmarks = []
        last_action = "Ready"

        while True:
            ok, frame = capture.read()
            if not ok:
                raise RuntimeError("The camera stopped providing frames")
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            timestamp_ms = time.monotonic_ns() // 1_000_000
            recognizer.recognize_async(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), timestamp_ms)

            completed = results.take()
            if completed is not None:
                result, result_timestamp = completed
                landmarks, action = process_result(result, result_timestamp, tracker)
                if action is not None:
                    last_action = controller.apply(action).message

            draw_hand(frame, landmarks)
            draw_overlay(frame, tracker, controller.state, last_action, "Simulation" if args.simulate else "Windows")
            cv2.imshow(WINDOW_NAME, frame)
            key = cv2.waitKey(1) & 0xFF
            if key in (27, ord("q"), ord("Q")):
                return 0
    except (OSError, RuntimeError) as exc:
        print(f"Error: {exc}")
        return 1
    except KeyboardInterrupt:
        return 0
    finally:
        if recognizer is not None:
            recognizer.close()
        if capture is not None:
            capture.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    raise SystemExit(run(parse_args()))
