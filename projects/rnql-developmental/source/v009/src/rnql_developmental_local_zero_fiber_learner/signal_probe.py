"""Non-normative diagnostics for continuous files outside the synthetic world.

A diagnostic never upgrades the scientific gate.  It can only show that the
I/O path and local-zero vocabulary operate on an external waveform.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
import struct
import wave

from relational_kernel.decision import Decision

from .model import RealSignalDiagnostic


def _block_means(samples: tuple[int, ...], width: int) -> tuple[int, ...]:
    if width <= 0:
        raise ValueError("block width must be positive")
    return tuple(
        sum(samples[start : start + width]) // len(samples[start : start + width])
        for start in range(0, len(samples), width)
        if samples[start : start + width]
    )


def read_pcm16_wav(path: str | Path) -> tuple[int, int, tuple[int, ...]]:
    source = Path(path)
    with wave.open(str(source), "rb") as handle:
        channels = handle.getnchannels()
        width = handle.getsampwidth()
        rate = handle.getframerate()
        frames = handle.getnframes()
        if width != 2 or handle.getcomptype() != "NONE":
            raise ValueError("diagnostic accepts only uncompressed PCM16 WAV")
        raw = handle.readframes(frames)
    values = struct.unpack("<" + "h" * (len(raw) // 2), raw)
    if channels == 1:
        mono = tuple(values)
    else:
        mono = tuple(
            sum(values[index : index + channels]) // channels
            for index in range(0, len(values), channels)
        )
    return rate, channels, mono


def diagnose_wav(path: str | Path, *, source_id: str, source_kind: str) -> RealSignalDiagnostic:
    rate, channels, raw = read_pcm16_wav(path)
    # The block width belongs to this diagnostic observer, not to the kernel.
    # It is encoded in the reason string and must be changed only by a new
    # adapter version.
    signal = _block_means(raw, 64)
    if len(signal) < 40:
        return RealSignalDiagnostic(
            source_id=source_id,
            source_kind=source_kind,
            status=Decision.BLOCK,
            sample_rate=rate,
            channel_count=channels,
            sample_count=len(raw),
            local_zero_candidates=0,
            repeated_curvature_words=0,
            predictive_split_candidates=0,
            reason="WAVEFORM_TOO_SHORT_FOR_THE_FROZEN_DELAY_CURVATURE_DIAGNOSTIC",
        )

    lag = 3
    embedded = tuple((signal[index], signal[index - lag]) for index in range(lag, len(signal)))
    velocities = tuple(
        (right[0] - left[0], right[1] - left[1])
        for left, right in zip(embedded, embedded[1:])
    )
    energies = tuple(max(abs(dx), abs(dy)) ** 2 for dx, dy in velocities)
    local_zeros = sum(
        int(energies[index] > energies[index - 1] and energies[index] > energies[index + 1])
        for index in range(1, len(energies) - 1)
    )

    turns: list[int] = []
    for left, right in zip(velocities, velocities[1:]):
        cross = left[0] * right[1] - left[1] * right[0]
        dot = left[0] * right[0] + left[1] * right[1]
        turns.append(1 if cross > 0 else -1 if cross < 0 else 2 if dot < 0 else 0)
    width = 8
    words = tuple(tuple(turns[index : index + width]) for index in range(len(turns) - width))
    counts = Counter(words)
    repeated = sum(1 for count in counts.values() if count >= 2)
    followers: dict[tuple[int, ...], set[int]] = defaultdict(set)
    for index, word in enumerate(words[:-1]):
        followers[word].add(turns[index + width])
    split_candidates = sum(1 for values in followers.values() if len(values) > 1)

    return RealSignalDiagnostic(
        source_id=source_id,
        source_kind=source_kind,
        status=Decision.ROUTE,
        sample_rate=rate,
        channel_count=channels,
        sample_count=len(raw),
        local_zero_candidates=local_zeros,
        repeated_curvature_words=repeated,
        predictive_split_candidates=split_candidates,
        reason=(
            "CONTINUOUS_WAVEFORM_PARSER_AND_LOCAL_CURVATURE_DIAGNOSTIC_EXECUTED;_"
            "THE_FILE_IS_PROJECT_GENERATED_AND_HAS_NO_GROUNDED_ACTION_OR_STATE_LABELS"
        ),
    )


def missing_measured_signal_diagnostic() -> RealSignalDiagnostic:
    return RealSignalDiagnostic(
        source_id="PHYSIONET_MIT_BIH_RECORD_100",
        source_kind="MEASURED_TWO_CHANNEL_AMBULATORY_ECG",
        status=Decision.BLOCK,
        sample_rate=360,
        channel_count=2,
        sample_count=0,
        local_zero_candidates=0,
        repeated_curvature_words=0,
        predictive_split_candidates=0,
        reason="MEASURED_SIGNAL_BYTES_NOT_PRESENT_IN_THE_SOURCE_LOCK;_NO_REAL_SIGNAL_SCIENTIFIC_CLAIM",
    )


__all__ = ["diagnose_wav", "missing_measured_signal_diagnostic", "read_pcm16_wav"]
