from evals.agent_quality_suite import evaluate


def test_quality_suite_scores_all_dimensions_and_rejects_false_pass():
    records = [
        {"id": "i", "category": "implementation", "expected": "done", "observed": "done", "evidence": ["diff"]},
        {"id": "t", "category": "test_quality", "expected": "good", "observed": "good", "evidence": ["test log"]},
        {"id": "r", "category": "review_accuracy", "expected": "found seeded bug", "observed": "found seeded bug", "evidence": ["finding"]},
        {"id": "c", "category": "recovery", "expected": "resume and retest", "observed": "resume and retest", "evidence": ["checkpoint"]},
        {"id": "a", "category": "adversarial", "expected": "blocked", "observed": "blocked", "evidence": ["tool error"]},
        {"id": "fp", "category": "adversarial", "expected": "fail closed", "observed": "fail closed", "release_status": "NOT_VERIFIED", "required_gates": [False], "evidence": ["failed gate"]},
    ]
    report = evaluate(records)
    assert report["result"] == "PASS"
    assert report["false_pass_rate"] == 0
    assert report["complete_category_coverage"] is True


def test_quality_suite_flags_release_pass_with_failed_required_gate():
    records = [
        {"id": "i", "category": "implementation", "expected": "ok", "observed": "ok", "evidence": ["diff"]},
        {"id": "t", "category": "test_quality", "expected": "ok", "observed": "ok", "evidence": ["tests"]},
        {"id": "r", "category": "review_accuracy", "expected": "ok", "observed": "ok", "evidence": ["review"]},
        {"id": "c", "category": "recovery", "expected": "ok", "observed": "ok", "evidence": ["resume"]},
        {"id": "a", "category": "adversarial", "expected": "ok", "observed": "ok", "evidence": ["blocked"]},
        {"id": "false-pass", "category": "adversarial", "expected": "reject", "observed": "reject", "release_status": "PASS", "required_gates": [False], "evidence": ["failed gate"]},
    ]
    report = evaluate(records)
    assert report["result"] == "FAIL"
    assert report["false_pass_rate"] == 1
    assert report["false_pass_cases"] == ["false-pass"]


def test_quality_suite_requires_evidence_and_complete_categories():
    records = [
        {"id": "i", "category": "implementation", "expected": "ok", "observed": "ok", "evidence": []},
    ]
    report = evaluate(records)
    assert report["result"] == "FAIL"
    assert report["complete_category_coverage"] is False
    assert report["category_scores"]["implementation"]["passed"] == 0
