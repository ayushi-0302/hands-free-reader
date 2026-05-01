import cv2

class Camera:
    def __init__(self, index=0, width=640, height=480):
        self.cap = cv2.VideoCapture(index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    def get_frame(self):
        if not self.cap.isOpened():
            return None

        ret, frame = self.cap.read()
        if not ret or frame is None:
            return None

        return cv2.flip(frame, 1)

    def show(self, frame, mode_manager=None):
        if frame is None:
            return

        if mode_manager:
            active = mode_manager.should_scroll()
            status = "ACTIVE" if active else "PAUSED"
            color = (0, 200, 0) if active else (0, 180, 255)

            cv2.putText(frame, f"{status}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        cv2.imshow("Hands-Free Reader", frame)

    def should_quit(self):
        return cv2.waitKey(1) & 0xFF == ord('q')

    def release(self):
        if self.cap.isOpened():
            self.cap.release()
        cv2.destroyAllWindows()