from __future__ import annotations
import math
from typing import Iterable, Sequence


def mean(xs: Iterable[float]) -> float:
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def mae(y_true: Sequence[float], y_pred: Sequence[float], mask: Sequence[bool]) -> float:
    return mean(abs(a - b) for a, b, m in zip(y_true, y_pred, mask) if m)


def rmse(y_true: Sequence[float], y_pred: Sequence[float], mask: Sequence[bool]) -> float:
    vals = [(a - b) ** 2 for a, b, m in zip(y_true, y_pred, mask) if m]
    return math.sqrt(mean(vals)) if vals else float("nan")


def corr(y_true: Sequence[float], y_pred: Sequence[float], mask: Sequence[bool]) -> float:
    xs = [b for a, b, m in zip(y_true, y_pred, mask) if m]
    ys = [a for a, b, m in zip(y_true, y_pred, mask) if m]
    if len(xs) < 2:
        return float("nan")
    mx, my = mean(xs), mean(ys)
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if vx <= 0 or vy <= 0:
        return float("nan")
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(vx * vy)


def slope_sign_accuracy(y_true: Sequence[float], y_pred: Sequence[float]) -> float:
    if len(y_true) < 2:
        return float("nan")
    ok = 0
    total = 0
    for i in range(len(y_true) - 1):
        dt = y_true[i + 1] - y_true[i]
        dp = y_pred[i + 1] - y_pred[i]
        if abs(dt) < 1e-12 and abs(dp) < 1e-12:
            ok += 1
        elif (dt > 0 and dp > 0) or (dt < 0 and dp < 0):
            ok += 1
        total += 1
    return ok / total if total else float("nan")
