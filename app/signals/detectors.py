import time


class HoldDetector:
    def __init__(self, threshold, hold_time, cooldown):
        self.threshold = threshold
        self.hold_time = hold_time
        self.cooldown = cooldown

        self.state = "IDLE"
        self.start_time = None
        self.last_trigger_time = 0

    def update(self, value):
        now = time.time()

        if now - self.last_trigger_time < self.cooldown:
            return False

        if value > self.threshold:
            if self.state == "IDLE":
                self.state = "HOLDING"
                self.start_time = now

            elif self.state == "HOLDING":
                if now - self.start_time >= self.hold_time:
                    self.state = "TRIGGERED"
                    self.last_trigger_time = now
                    return True

        else:
            self.state = "IDLE"
            self.start_time = None

        # reset after trigger only when signal drops
        if self.state == "TRIGGERED" and value <= self.threshold:
            self.state = "IDLE"
            self.start_time = None

        return False


class BlinkDetector:
    def __init__(self, threshold, hold_time, cooldown):
        self.threshold = threshold
        self.hold_time = hold_time
        self.cooldown = cooldown

        self.state = "IDLE"
        self.start_time = None
        self.last_trigger_time = 0

    def update(self, ear):
        now = time.time()

        if now - self.last_trigger_time < self.cooldown:
            return False

        if ear < self.threshold:
            if self.state == "IDLE":
                self.state = "HOLDING"
                self.start_time = now

            elif self.state == "HOLDING":
                if now - self.start_time >= self.hold_time:
                    self.state = "TRIGGERED"
                    self.last_trigger_time = now
                    return True

        else:
            self.state = "IDLE"
            self.start_time = None

        if self.state == "TRIGGERED" and ear >= self.threshold:
            self.state = "IDLE"
            self.start_time = None

        return False