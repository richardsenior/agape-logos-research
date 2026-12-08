from pathlib import Path

from rnql_developmental_local_zero_fiber_learner.report import write_reports

root = Path(__file__).resolve().parents[1]
report = write_reports(root)
print(report["status"].value)
print("real signal:", report["real_signal_status"].value)
