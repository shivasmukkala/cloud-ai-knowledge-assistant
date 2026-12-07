import pytest

from app.retrieval.bm25 import BM25Index, query_coverage, tokenize
from app.retrieval.chunking import chunk_document


def test_tokenize_drops_stopwords_and_stems():
    assert tokenize("How do I roll back the Deployments?") == ["roll", "back", "deploy"]


def test_chunking_respects_sections_and_overlap():
    words = " ".join(f"w{i}" for i in range(50))
    doc = f"# Title\n\n## Part A\n{words}\n\n## Part B\nshort section"
    chunks = chunk_document("doc.md", doc, size=20, overlap=5)
    titles = [c.title for c in chunks]
    assert titles.count("Title > Part A") == 3  # 50 words, step 15 -> 3 chunks
    assert chunks[-1].title == "Title > Part B"
    assert chunks[0].text.split()[-5:] == chunks[1].text.split()[:5]


def test_chunking_rejects_bad_overlap():
    with pytest.raises(ValueError):
        chunk_document("doc.md", "# T\ntext", size=10, overlap=10)


def test_bm25_ranks_the_relevant_chunk_first():
    index = BM25Index()
    index.add(chunk_document("a.md", "# Rollback\nUse kubectl rollout undo to roll back."))
    index.add(chunk_document("b.md", "# Secrets\nStore secrets in Secrets Manager."))
    results = index.search("how to roll back a deployment")
    assert results[0].chunk.source == "a.md"


def test_query_coverage():
    assert query_coverage("rotate secret", "how to rotate a secret") == 1.0
    assert query_coverage("football match", "kubernetes rollout") == 0.0


@pytest.mark.parametrize(
    "question,expected",
    [
        ("Terraform error acquiring the state lock", "runbooks/terraform-state-lock.md"),
        ("node high CPU alert", "runbooks/high-cpu-alert.md"),
        ("how long are images kept in ECR", "faq/ci-cd-pipeline.md"),
    ],
)
def test_knowledge_base_retrieval(service, question, expected):
    assert service.search(question)[0].chunk.source == expected
