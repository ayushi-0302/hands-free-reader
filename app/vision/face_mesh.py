import mediapipe as mp


class FaceMesh:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh

        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )

    def process(self, frame):
        if frame is None:
            return None

        rgb = frame[:, :, ::-1]
        results = self.face_mesh.process(rgb)

        if results.multi_face_landmarks:
            return results.multi_face_landmarks[0].landmark

        return None

    def close(self):
        if self.face_mesh:
            self.face_mesh.close()