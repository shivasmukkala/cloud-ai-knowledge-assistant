"""Measure retrieval and answer quality on a fixed question set.

Usage: python -m eval.run_eval [--provider extractive|ollama|anthropic]

Metrics
- retrieval hit@k: the expected document is among the retrieved passages
- MRR: mean reciprocal rank of the expected document
- answer contains key fact: the answer includes the expected phrase
- correct refusal: off-topic questions get the "not covered" answer
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.config import Settings
from app.service import KnowledgeService

QUESTIONS = Path(__file__).with_name("questions.jsonl")


def run(provider: str = "extractive") -> dict:
    service = KnowledgeService(Settings(llm_provider=provider))
    cases = [json.loads(line) for line in QUESTIONS.read_text().splitlines() if line.strip()]
    hits = rr = facts = answerable = refusals = unanswerable = 0
    failures = []
    for case in cases:
        result = service.ask(case["question"])
        expected = case["expected_source"]
        if expected is None:
            unanswerable += 1
            if not result.grounded:
                refusals += 1
            else:
                failures.append(f"should refuse: {case['question']}")
            continue
        answerable += 1
        sources = [s.chunk.source for s in result.sources]
        if expected in sources:
            hits += 1
            rr += 1 / (sources.index(expected) + 1)
        else:
            failures.append(f"missed source: {case['question']}")
        if all(p.lower() in result.answer.lower() for p in case["must_contain"]):
            facts += 1
        else:
            failures.append(f"missing fact {case['must_contain']}: {case['question']}")
    report = {
        "provider": provider,
        "questions": len(cases),
        "retrieval_hit_at_k": round(hits / answerable, 3),
        "mrr": round(rr / answerable, 3),
        "answer_contains_key_fact": round(facts / answerable, 3),
        "correct_refusals": round(refusals / unanswerable, 3) if unanswerable else None,
        "failures": failures,
    }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", default="extractive")
    print(json.dumps(run(parser.parse_args().provider), indent=2))
