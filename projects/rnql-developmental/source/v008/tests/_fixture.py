from functools import lru_cache

from rnql_developmental_motor_trace_learner.controls import run_controls
from rnql_developmental_motor_trace_learner.learner import learn, score_holdout
from rnql_developmental_motor_trace_learner.memory import build_relation_memory
from rnql_developmental_motor_trace_learner.report import build_report
from rnql_developmental_motor_trace_learner.world import build_world


@lru_cache(maxsize=1)
def world():
    return build_world()


@lru_cache(maxsize=1)
def model():
    return learn(world().train_streams)


@lru_cache(maxsize=1)
def holdout():
    return score_holdout(model(), world().holdout_streams, world().truth)


@lru_cache(maxsize=1)
def memory():
    return build_relation_memory(model())


@lru_cache(maxsize=1)
def controls():
    return {item.control_id: item for item in run_controls(model(), world())}


@lru_cache(maxsize=1)
def report():
    return build_report()
