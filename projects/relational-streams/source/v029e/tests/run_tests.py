from __future__ import annotations
import inspect
import test_gate


def main() -> None:
    tests = [(name, fn) for name, fn in inspect.getmembers(test_gate, inspect.isfunction) if name.startswith("test_")]
    failures = []
    for name, fn in tests:
        try:
            fn()
            print(f"PASS {name}")
        except Exception as exc:
            failures.append((name, repr(exc)))
            print(f"FAIL {name}: {exc!r}")
    print(f"{len(tests)-len(failures)}/{len(tests)} tests passed")
    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
