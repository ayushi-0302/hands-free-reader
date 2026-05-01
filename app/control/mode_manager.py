import time

class ModeManager:
    def __init__(self, config):
            self.config = config
            self.auto_scroll = False
            self.last_toggle_time = 0

            self.scroll_interval = config.get("timings", "scroll_interval") or 1.2
            self.cooldown = config.get("timings", "cooldown") or 0.8

    def toggle(self):
        """Standard flip-flop (usually for blinks)"""
        now = time.time()
        if now - self.last_toggle_time < self.cooldown:
            return
        
        self.auto_scroll = not self.auto_scroll
        self.last_toggle_time = now
        self._print_status()

    def start(self):
        """Explicitly turn ON (for 'Start', 'Resume' voice commands)"""
        if not self.auto_scroll:
            self.auto_scroll = True
            self.last_toggle_time = time.time()
            self._print_status()

    def stop(self):
        """Explicitly turn OFF (for 'Stop', 'Pause' voice commands or face loss)"""
        if self.auto_scroll:
            self.auto_scroll = False
            self.last_toggle_time = time.time()
            self._print_status()

    def _print_status(self):
        status = "ACTIVE" if self.auto_scroll else "PAUSED"
        print(f"[CONTROL] Mode changed to: {status}")

    def should_scroll(self):
        return self.auto_scroll

    def get_status(self):
        return {"auto_scroll": self.auto_scroll}