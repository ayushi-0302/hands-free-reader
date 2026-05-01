import numpy as np

class Calibrator:
    def __init__(self, sample_duration=3.0):
        self.sample_duration = sample_duration
        self.ear_samples = []
        self.mouth_samples = []

    def collect(self, ear, mouth):
        if ear is None or mouth is None:
            return
        self.ear_samples.append(ear)
        self.mouth_samples.append(mouth)

    def compute_thresholds(self):
        if len(self.ear_samples) < 10:
            return None

        ear_arr = np.array(self.ear_samples)
        mouth_arr = np.array(self.mouth_samples)

        ear_clean = ear_arr[(ear_arr > np.percentile(ear_arr, 5)) &
                            (ear_arr < np.percentile(ear_arr, 95))]
        mouth_clean = mouth_arr[(mouth_arr > np.percentile(mouth_arr, 5)) &
                                (mouth_arr < np.percentile(mouth_arr, 95))]

        avg_ear = np.mean(ear_clean) if len(ear_clean) else np.mean(ear_arr)
        avg_mouth = np.mean(mouth_clean) if len(mouth_clean) else np.mean(mouth_arr)

        thresholds = {
            "ear_blink": round(avg_ear * 0.75, 3),
            "mouth_open": round(avg_mouth + 0.08, 3)
        }

        print(f"\n[calibration] ear baseline: {avg_ear:.3f}")
        print(f"[calibration] blink threshold: {thresholds['ear_blink']}")
        print(f"[calibration] mouth baseline: {avg_mouth:.3f}")

        return thresholds