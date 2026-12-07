from eval.run_eval import run


def test_eval_quality_gate():
    """Fails CI if a change makes retrieval or refusals worse."""
    report = run("extractive")
    assert report["retrieval_hit_at_k"] >= 0.9
    assert report["correct_refusals"] == 1.0
    assert report["answer_contains_key_fact"] >= 0.8
