class CommandRouter:
    def __init__(self, config):
        self.config = config
        self.gesture_map = config.get("gestures")

    def normalize_voice(self, voice_command):
        if not voice_command:
            return None

        cmd = voice_command.lower().strip()

        if any(word in cmd for word in ["down", "next", "forward"]):
            return "SCROLL_DOWN"

        if any(word in cmd for word in ["up", "back", "previous"]):
            return "SCROLL_UP"

        if any(word in cmd for word in ["start", "resume", "go", "play"]):
            return "START_SCROLL"

        if any(word in cmd for word in ["stop", "pause", "hold"]):
            return "STOP_SCROLL"

        return None

    def resolve(self, gesture_events, voice_command):
        actions = []

        # voice
        normalized_voice = self.normalize_voice(voice_command)

        if normalized_voice:
            actions.append(normalized_voice)
            return actions

        # gestures
        for action_key, gesture_name in self.gesture_map.items():
            if gesture_events.get(gesture_name):

                if action_key == "toggle_scroll":
                    actions.append("TOGGLE_SCROLL")

                elif action_key == "previous_page":
                    actions.append("SCROLL_UP")

        return actions