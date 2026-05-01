import numpy as np

# ── Landmark indices ─────────────────────────────
LEFT_EYE  = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33,  160, 158, 133, 153, 144]

MOUTH_TOP    = 13
MOUTH_BOTTOM = 14
MOUTH_LEFT   = 61
MOUTH_RIGHT  = 291


def _to_px(landmarks, indices, w, h):
    return [(int(landmarks[i].x * w), int(landmarks[i].y * h)) for i in indices]


def eye_aspect_ratio(landmarks, w, h):
    left_pts  = _to_px(landmarks, LEFT_EYE,  w, h)
    right_pts = _to_px(landmarks, RIGHT_EYE, w, h)

    def ear(pts):
        v1 = np.linalg.norm(np.array(pts[1]) - np.array(pts[5]))
        v2 = np.linalg.norm(np.array(pts[2]) - np.array(pts[4]))
        h1 = np.linalg.norm(np.array(pts[0]) - np.array(pts[3]))
        return (v1 + v2) / (2.0 * h1 + 1e-6)

    return (ear(left_pts) + ear(right_pts)) / 2.0


def mouth_open_ratio(landmarks, w, h):
    top    = np.array([landmarks[MOUTH_TOP].x * w,    landmarks[MOUTH_TOP].y * h])
    bottom = np.array([landmarks[MOUTH_BOTTOM].x * w, landmarks[MOUTH_BOTTOM].y * h])
    left   = np.array([landmarks[MOUTH_LEFT].x * w,   landmarks[MOUTH_LEFT].y * h])
    right  = np.array([landmarks[MOUTH_RIGHT].x * w,  landmarks[MOUTH_RIGHT].y * h])

    return np.linalg.norm(top - bottom) / (np.linalg.norm(left - right) + 1e-6)