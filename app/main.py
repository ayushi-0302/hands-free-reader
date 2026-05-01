import time
import sys

from app.config import Config

# input
from app.input.camera import Camera
from app.input.voice import VoiceListener

# vision
from app.vision.face_mesh import FaceMesh
from app.vision.metrics import eye_aspect_ratio, mouth_open_ratio

# signals
from app.signals.smoothing import EMAFilter
from app.signals.detectors import BlinkDetector, HoldDetector

# control
from app.control.mode_manager import ModeManager
from app.control.command_router import CommandRouter

# output
from app.output.actions import ActionExecutor

# calibration
from app.vision.calibrator import Calibrator


def main():
    print("\n=== Hands-Free Accessible Reader ===")
    print("[INFO] press 'q' in the camera window to exit")

    config = Config()

    cam = Camera()
    face_mesh = FaceMesh()

    mode_manager = ModeManager(config)
    router = CommandRouter(config)
    executor = ActionExecutor()

    ear_filter = EMAFilter(alpha=config.get("smoothing", "alpha"))
    mouth_filter = EMAFilter(alpha=config.get("smoothing", "alpha"))

    blink_detector = BlinkDetector(
        threshold=config.get("thresholds", "ear_blink"),
        hold_time=config.get("timings", "blink_hold"),
        cooldown=config.get("timings", "cooldown")
    )

    mouth_detector = HoldDetector(
        threshold=config.get("thresholds", "mouth_open"),
        hold_time=config.get("timings", "mouth_hold"),
        cooldown=config.get("timings", "cooldown")
    )

    voice = None
    if config.get("accessibility", "voice_enabled"):
        voice = VoiceListener(model_path="vosk_model")
        voice.start()

    # calibration
    print("\n>>> calibrating: keep eyes open, mouth closed")
    calibrator = Calibrator(sample_duration=3.0)
    start_time = time.time()

    while time.time() - start_time < 3.0:
        frame = cam.get_frame()
        if frame is None:
            time.sleep(0.01)
            continue

        landmarks = face_mesh.process(frame)

        if landmarks:
            h, w = frame.shape[:2]
            ear = eye_aspect_ratio(landmarks, w, h)
            mouth = mouth_open_ratio(landmarks, w, h)
            calibrator.collect(ear, mouth)
        else:
            print("[calibration] no face detected")

        if hasattr(cam, "show"):
            cam.show(frame, None)

    new_thresholds = calibrator.compute_thresholds()

    if new_thresholds:
        blink_detector.threshold = new_thresholds["ear_blink"]
        mouth_detector.threshold = new_thresholds["mouth_open"]
        print("[ok] calibration applied\n")
    else:
        print("[warn] calibration failed, using defaults\n")

    # main loop
    last_scroll_time = 0
    scroll_interval = config.get("timings", "scroll_interval")
    frame_count = 0

    try:
        while True:
            frame = cam.get_frame()
            if frame is None:
                time.sleep(0.01)
                continue

            landmarks = face_mesh.process(frame)
            now = time.time()

            gesture_events = {"blink": False, "mouth": False}

            if landmarks:
                h, w = frame.shape[:2]

                ear = ear_filter.update(eye_aspect_ratio(landmarks, w, h))
                mouth = mouth_filter.update(mouth_open_ratio(landmarks, w, h))

                frame_count += 1
                if frame_count % 30 == 0:
                    status = "▼" if mode_manager.should_scroll() else "⏸"
                    print(f"[{status}] ear:{ear:.3f} mouth:{mouth:.3f}")

                gesture_events["blink"] = blink_detector.update(ear)
                gesture_events["mouth"] = mouth_detector.update(mouth)

            else:
                if config.get("accessibility", "auto_pause_on_face_loss"):
                    if mode_manager.should_scroll():
                        mode_manager.stop()
                        print("[system] face lost -> paused")

            voice_command = voice.get_command() if voice else None

            actions = router.resolve(gesture_events, voice_command)

            for action in actions:
                if action == "TOGGLE_SCROLL":
                    mode_manager.toggle()

                elif action == "START_SCROLL":
                    mode_manager.start()

                elif action == "STOP_SCROLL":
                    mode_manager.stop()

                else:
                    executor.execute([action])

            if mode_manager.should_scroll():
                if now - last_scroll_time > scroll_interval:
                    executor.execute(["SCROLL_DOWN"])
                    last_scroll_time = now

            if hasattr(cam, "show"):
                cam.show(frame, mode_manager)

            if hasattr(cam, "should_quit") and cam.should_quit():
                break

            time.sleep(0.01)

    except KeyboardInterrupt:
        print("\n[info] interrupted")

    except Exception as e:
        print(f"\n[error] {e}")

    finally:
        print("[info] shutting down...")
        if voice:
            voice.running = False
        cam.release()
        face_mesh.close()
        sys.exit()


if __name__ == "__main__":
    main()