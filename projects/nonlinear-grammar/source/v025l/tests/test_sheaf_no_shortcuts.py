from __future__ import annotations

import inspect

from mrk_core import layered_sheaf


def test_graph_correspondence_does_not_read_event_coordinates():
    source = inspect.getsource(layered_sheaf.enumerate_structural_correspondences)
    assert ".point" not in source
    assert "events[" not in source


def test_runtime_learner_does_not_read_hidden_truth():
    source = inspect.getsource(layered_sheaf.learn_local_decoder_sheaf)
    assert "true_correspondence" not in source
    assert "audit_only_world" not in source


def test_runtime_negotiator_does_not_read_hidden_truth():
    source = inspect.getsource(layered_sheaf.negotiate_correspondence_and_sheaf)
    assert "true_correspondence" not in source
    assert "audit_only_world" not in source


def test_event_schema_contains_no_shared_event_id():
    fields = set(layered_sheaf.LocalEvent.__dataclass_fields__)
    assert "shared_event_id" not in fields
    assert "physical_event_id" not in fields
    assert "local_id" in fields


def test_layered_compiler_keeps_ordered_operation_list():
    source = inspect.getsource(layered_sheaf.LayeredCompiler.with_modifier)
    assert "self.operations + (primitive,)" in source
    assert "(primitive,) + self.operations" in source


def test_out_of_cover_translation_has_no_global_fallback():
    source = inspect.getsource(layered_sheaf.LocalDecoderSheaf.section_for_event)
    assert "return None" in source


def test_sheaf_gluing_requires_overlap_identity():
    source = inspect.getsource(layered_sheaf.learn_local_decoder_sheaf)
    assert "overlap_exact" in source
    assert "LOCAL_SECTION_OR_OVERLAP_FAILURE" in source
