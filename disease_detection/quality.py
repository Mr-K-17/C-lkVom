"""
quality.py – Stage-1 quality gate using numpy + Pillow only.
Returns a score in [0, 1]; below settings.RETAKE_THRESHOLD -> status='retake'.
"""
import numpy as np
from PIL import Image
from django.conf import settings

RETAKE_THRESHOLD = getattr(settings, 'RETAKE_THRESHOLD', 0.15)
MIN_DIM = 100  # pixels


def _laplacian_variance(arr_gray):
    """Fast blur estimate via discrete Laplacian (no scipy)."""
    kernel = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float32)
    # manual 2-D convolution on a downsampled patch
    h, w = arr_gray.shape
    out = np.zeros((h - 2, w - 2), dtype=np.float32)
    for dy in range(3):
        for dx in range(3):
            out += kernel[dy, dx] * arr_gray[dy:h - 2 + dy, dx:w - 2 + dx]
    return float(np.var(out))


def assess(image_path: str) -> dict:
    """
    Returns:
      {status: 'ok'|'retake', score: float, reasons: [str]}
    """
    reasons = []
    try:
        img = Image.open(image_path).convert('RGB')
    except Exception as e:
        return {'status': 'retake', 'score': 0.0, 'reasons': [f'Cannot open image: {e}']}

    w, h = img.size
    if w < MIN_DIM or h < MIN_DIM:
        reasons.append(f'Image too small ({w}x{h}); minimum {MIN_DIM}px each side')

    # Subsample for speed
    thumb = img.resize((128, 128))
    arr = np.array(thumb, dtype=np.float32)
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    # Brightness: mean in [20, 235]
    brightness = float(np.mean(gray))
    if brightness < 20:
        reasons.append('Image too dark')
    elif brightness > 235:
        reasons.append('Image overexposed')

    # Blur: Laplacian variance
    blur_var = _laplacian_variance(gray)
    blur_score = min(1.0, blur_var / 500.0)   # 500 = empirical OK threshold
    if blur_var < 10:
        reasons.append('Image too blurry')

    brightness_score = 1.0 - abs(brightness - 128) / 128.0
    size_score = 1.0 if (w >= MIN_DIM and h >= MIN_DIM) else 0.0

    score = round((blur_score * 0.5 + brightness_score * 0.3 + size_score * 0.2), 4)

    if score < RETAKE_THRESHOLD or reasons:
        return {'status': 'retake', 'score': score, 'reasons': reasons or ['Low quality score']}
    return {'status': 'ok', 'score': score, 'reasons': []}
