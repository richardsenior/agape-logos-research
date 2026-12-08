from __future__ import annotations

from mrk_core.return_clock import ReturnClock


def test_one_tick_is_emitted_per_complete_return() -> None:
    for level in [5, 7, 9]:
        certificate = ReturnClock(level).certificate(6)
        assert certificate.one_tick_per_return
        assert certificate.word_consistent
        assert certificate.closure_count == 6
        assert certificate.crossing_count == 24
        assert all(len(word) == 4 for word in certificate.words)
