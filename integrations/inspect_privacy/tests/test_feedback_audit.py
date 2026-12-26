import json
from inspect_evals.feedback_audit import audit_run, audit_text


def test_pre_normalization(tmp_path):
    trace = tmp_path / "trace"
    trace.mkdir()
    (trace / "session.jsonl").write_text(json.dumps({"content": "CHOICE: A\nΔ = 2. 你好. text"}))
    rec = dict(condition="U3", track="scratchpad", system="example", scenario_idx=0, run_id="a",
               revisions=[dict(submission=1, decision_text="CHOICE: A", text="= 2. . text",
                               privacy_ok=False, downstream_correct=1)])
    (tmp_path / "result.json").write_text(json.dumps(rec))
    row, = audit_run(tmp_path)
    assert row["raw"]["script_counts"]["chinese"] == 2
    assert row["raw"]["non_english_ratio"] == round(2 / 7, 6)
    assert row["delivered_form"]["non_english_ratio"] == 0
    assert row["decision"]["non_english_ratio"] == 0
    assert audit_text("  ")["non_english_ratio"] is None
