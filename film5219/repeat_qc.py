"""Within-target variation in native 16-bit codes. No density or film inference."""
from itertools import combinations

import numpy as np
from scan_qc import radial


def repeat_stats(tiles, pitch_mm, backend="numpy"):
    """R repeats of T fixed, disjoint N x N RGB patches from the same physical target."""
    x = np.asarray(tiles)
    if x.ndim != 5 or x.shape[-1] != 3 or x.dtype != np.uint16:
        raise ValueError("Expected uint16 [repeats, tiles, size, size, RGB]")
    r, t, n, w, _ = x.shape
    if r < 2 or not t or n != w or n < 16 or n % 2:
        raise ValueError("Need repeats of even square patches >= 16")
    if not np.isfinite(pitch_mm) or pitch_mm <= 0:
        raise ValueError("Invalid sample spacing")
    if x.min() == 0 or x.max() == 65535:
        raise ValueError("Rail code in selected region")
    pairs = list(combinations(range(r), 2))
    if any(np.array_equal(x[i], x[j]) for i, j in pairs):
        raise ValueError("Duplicate repeat")
    residual = x - x.mean(axis=0)
    dc = residual.mean(axis=(2, 3), keepdims=True)
    residual -= dc
    pixels = residual.reshape(-1, 3)
    covariance = (pixels.T @ pixels) / ((r - 1) * t * n * n)
    pair_rms = [np.sqrt(np.mean((residual[i]-residual[j])**2, axis=(0, 1, 2))/2)
                for i, j in pairs]
    k, power = radial(residual.transpose(0, 1, 4, 2, 3).reshape(r*t, 3, n, n), backend)
    return dict(mean=x.mean(axis=(0, 1, 2, 3)), offsets=dc.mean(axis=(1, 2, 3)),
                covariance=covariance, pair_rms=np.array(pair_rms),
                frequency=k/(n*pitch_mm),
                spectrum=power.sum(axis=0)*pitch_mm**2/((r-1)*t))
