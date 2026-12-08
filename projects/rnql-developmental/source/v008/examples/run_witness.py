from rnql_developmental_motor_trace_learner.report import build_report

report = build_report()
print(report["status"].value)
print(report["noncommutative_algebra"]["normal_form"])
