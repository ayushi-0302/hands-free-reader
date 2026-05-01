import pyautogui
import pygetwindow as gw
import time

pyautogui.FAILSAFE = False

class ActionExecutor:
    def __init__(self):
        pyautogui.PAUSE = 0.01
        self.target_titles = ["Chrome", "Edge", "Firefox"]
        self.last_focus_time = 0
        self.focus_cooldown = 1.0

    def _ensure_focus(self):
        now = time.time()
        if now - self.last_focus_time < self.focus_cooldown:
            return True

        try:
            for title in self.target_titles:
                windows = gw.getWindowsWithTitle(title)
                if windows:
                    window = windows[0]

                    if not window.isActive:
                        if window.isMinimized:
                            window.restore()
                        window.activate()
                        time.sleep(0.08)

                    center_x = window.left + (window.width // 2)
                    center_y = window.top + (window.height // 2)

                    curr_x, curr_y = pyautogui.position()
                    if abs(curr_x - center_x) > 120 or abs(curr_y - center_y) > 120:
                        pyautogui.moveTo(center_x, center_y, duration=0.05)

                    self.last_focus_time = now
                    return True
            return False
        except Exception as e:
            print(f"[focus error] {e}")
            return False

    def execute(self, actions):
        for action in actions:
            if action in ["SCROLL_DOWN", "SCROLL_UP", "NEXT_PAGE", "PREV_PAGE"]:
                self._ensure_focus()

            if action == "SCROLL_DOWN":
                for _ in range(3):
                    pyautogui.scroll(-40)
                    time.sleep(0.01)
                print("[action] down")

            elif action == "SCROLL_UP":
                for _ in range(3):
                    pyautogui.scroll(40)
                    time.sleep(0.01)
                print("[action] up")

            elif action == "NEXT_PAGE":
                pyautogui.press("pagedown")
                print("[action] pagedown")

            elif action == "PREV_PAGE":
                pyautogui.press("pageup")
                print("[action] pageup")