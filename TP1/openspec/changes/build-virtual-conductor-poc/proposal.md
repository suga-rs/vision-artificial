## Why

This project needs a small, understandable proof of concept that demonstrates how hand gestures captured by a webcam can control Windows media without a keyboard or mouse. The implementation should prioritize a clear real-time demonstration and readable code over extensibility, exhaustive testing, or production-level abstractions.

## What Changes

- Add a Python desktop application that captures and mirrors webcam video, detects one hand with MediaPipe, and displays its landmarks.
- Recognize stable finger configurations and deliberate vertical or horizontal movements inside a visible active zone.
- Map a held fist to play/pause, a held open palm to mute/unmute, and a two-finger vertical movement to 5% volume changes.
- Optionally map a one-finger horizontal swipe to previous/next track after the three primary controls work reliably.
- Show the detected gesture, movement, last action, volume percentage, and playback/mute status in the OpenCV window.
- Ignore low-confidence, ambiguous, diagonal, too-small, out-of-zone, or cooling-down input.
- Provide a simulation mode so gesture recognition can be demonstrated without changing Windows media state.
- Keep the project deliberately light: a simple module layout, concise comments, a short setup guide, and only focused tests for deterministic gesture logic.

## Capabilities

### New Capabilities

- `virtual-conductor-control`: Real-time single-hand gesture recognition, Windows media control, visual feedback, safe input filtering, and graceful shutdown for the virtual conductor proof of concept.

### Modified Capabilities

None.

## Impact

- Adds a small Python 3.10/3.11 application intended for Windows 10 or 11.
- Introduces runtime dependencies on MediaPipe, OpenCV, NumPy, pycaw, and comtypes, plus Windows media-key integration through `ctypes`.
- Requires a webcam, local camera permission, and a MediaPipe model asset when the Tasks API is used.
- Does not add a database, network service, user accounts, image storage, custom model training, or cross-platform support.
