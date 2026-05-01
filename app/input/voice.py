import os
import json
import queue
import threading
import time
import sounddevice as sd
from vosk import Model, KaldiRecognizer

class VoiceListener:
    def __init__(self, model_path="vosk_model"):
        self.command = None
        self.running = False
        self.audio_queue = queue.Queue(maxsize=20)

        self.last_command = None
        self.last_command_time = 0
        self.command_cooldown = 1.5

        if not os.path.exists(model_path):
            print(f"[voice error] model not found at '{model_path}'")
            self.enabled = False
            return

        self.model = Model(model_path)
        self.recognizer = KaldiRecognizer(self.model, 16000)
        self.recognizer.SetWords(True)
        self.enabled = True

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            print(f"[voice status] {status}")
        try:
            self.audio_queue.put_nowait(bytes(indata))
        except queue.Full:
            pass

    def start(self):
        if not self.enabled:
            return
        self.running = True
        threading.Thread(target=self._listen_loop, daemon=True).start()
        print("[voice] listener started")

    def _listen_loop(self):
        with sd.RawInputStream(
            samplerate=16000,
            blocksize=8000,
            dtype='int16',
            channels=1,
            callback=self._audio_callback
        ):
            while self.running:
                try:
                    data = self.audio_queue.get(timeout=1)
                except queue.Empty:
                    continue

                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    text = result.get("text", "").strip().lower()
                    words = result.get("result", [])

                    if text:
                        avg_conf = self._calculate_avg_confidence(words)

                        if avg_conf >= 0.62 and self._is_valid_speech(text, words):
                            self._emit_command(text)

    def _calculate_avg_confidence(self, words):
        if not words:
            return 0.0
        return sum(w.get("conf", 0) for w in words) / len(words)

    def _is_valid_speech(self, text, words):
        if len(words) < 1:
            return False

        valid_keywords = {
            "scroll", "start", "stop", "pause",
            "up", "down", "back", "previous", "next"
        }

        spoken_words = set(text.split())
        return not valid_keywords.isdisjoint(spoken_words)

    def _emit_command(self, text):
        now = time.time()

        is_new = (text != self.last_command)
        is_timed_out = (now - self.last_command_time > self.command_cooldown)

        if is_new or is_timed_out:
            self.command = text
            self.last_command = text
            self.last_command_time = now
            print(f"[voice] accepted: {text}")

    def get_command(self):
        cmd = self.command
        self.command = None
        return cmd