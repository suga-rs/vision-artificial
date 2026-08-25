## 1. Minimal Setup

- [x] 1.1 Create the flat `main.py`, `gesture.py`, and `media_control.py` structure plus `requirements.txt`; verify Python 3.10/3.11 can install the listed dependencies and import each module.
- [x] 1.2 Add the official MediaPipe gesture model at the documented local path and verify the application can initialize a `LIVE_STREAM` recognizer for up to two hands while allowing actions only when exactly one is detected.

## 2. Gesture State

- [x] 2.1 Implement timestamped sample handling, confidence/active-zone checks, smoothing, and stable fist/open-palm holds in `gesture.py`; verify focused synthetic tests emit play/pause at 0.5 seconds and mute at 0.8 seconds, but not earlier.
- [x] 2.2 Implement dominant-axis motion classification for two-finger vertical gestures and index-only horizontal gestures; verify synthetic tests accept threshold-crossing movement and reject small or diagonal movement.
- [x] 2.3 Implement cooldown and neutral/new-movement re-arming; verify a focused test proves a held pose emits one action and a newly armed gesture can emit the next action.

## 3. Media Actions

- [x] 3.1 Implement the simulation controller with local volume, mute, and playback state; verify every semantic action returns an updated description without calling a Windows API.
- [x] 3.2 Implement the Windows controller with pycaw/comtypes volume and mute operations plus `ctypes` media commands; verify volume changes by exactly 5 percentage points within 0-100 and a media player receives one play/pause command.

## 4. Live Application

- [ ] 4.1 Implement mirrored webcam capture, asynchronous MediaPipe result handoff, single-hand landmark drawing, and active-zone filtering in `main.py`; verify the live window remains responsive and draws all detected landmarks for one hand.
- [ ] 4.2 Connect recognized actions to the selected real or simulated controller and draw gesture, direction, action, volume, mute, and playback status; verify each primary gesture updates the overlay within approximately 500 ms under normal conditions.
- [ ] 4.3 Add clear initialization errors and `Esc`/`Q` shutdown with cleanup in `finally`; verify unavailable camera/model errors are understandable and both exit keys release the camera and close the window.

## 5. Focused Validation

- [ ] 5.1 Add a short README containing setup, run/simulation commands, threshold locations, and a compact manual checklist; verify a fresh environment can follow it to open the camera demo.
- [ ] 5.2 Manually run 10 normal-lighting attempts for each primary gesture, including both hands and common invalid inputs; verify at least 8/10 valid attempts succeed, held poses act once, and low-confidence/out-of-zone/diagonal input does nothing.
- [x] 5.3 Only after the primary controls pass task 5.2, enable previous/next track swipes and verify one clear right/left index swipe sends exactly one corresponding command; otherwise leave track navigation disabled and documented as optional.
