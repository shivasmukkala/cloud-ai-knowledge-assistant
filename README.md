# Cloud AI Knowledge Assistant

Ask a question about cloud operations ("How do I roll back a failed deployment?") and get a short answer **with the runbook passages it came from**. If the knowledge base doesn't cover the question, the assistant says so instead of guessing.

It is a retrieval-augmented generation (RAG) service built the way I'd ship a production platform component: a typed API, tests and an evaluation quality gate in CI, a hardened container, and Terraform to deploy it on AWS.

![CI](https://github.com/shivasmukkala/cloud-ai-knowledge-assistant/actions/workflows/ci.yml/badge.svg)

## What it does

| | |
|---|---|
| **Answers with citations** | Every answer cites the passages it used, as `[1]`, `[2]`, and returns them with scores. |
| **Refuses off-topic questions** | A relevance guardrail skips the LLM entirely when nothing relevant is found, so it can't invent an answer. |
| **Pluggable LLM** | `extractive` (no LLM, works offline), `ollama` (local model, no data leaves the machine) or `anthropic` (Claude API). Switch with one environment variable. |
| **Measured quality** | `eval/` holds a question set. CI fails if retrieval accuracy or refusals get worse. |
| **Production-minded delivery** | Non-root Docker image with health check, Trivy scan in CI, Terraform for AWS App Runner + ECR + Secrets Manager with least-privilege IAM. |

## Architecture

```mermaid
flowchart LR
    U[User / support tool] -->|POST /ask| API[FastAPI service]
    API --> R[Retriever<br/>BM25 over chunked runbooks]
    R --> KB[(Markdown knowledge base)]
    R --> G{Relevant enough?}
    G -->|no| N[“Not covered, raise a ticket”]
    G -->|yes| L[Answer generator<br/>extractive / Ollama / Claude]
    L --> A[Answer + cited sources]
```

```mermaid
flowchart LR
    Dev[Push / PR] --> CI[GitHub Actions<br/>ruff · pytest · eval gate]
    CI --> IMG[Docker build · smoke test · Trivy scan]
    CI --> TF[terraform fmt + validate]
    IMG --> ECR[(Amazon ECR)]
    ECR --> AR[AWS App Runner<br/>autoscaling 1–3]
    SM[(Secrets Manager<br/>Anthropic key)] --> AR
```

**Design choices**

- **BM25 retrieval, not embeddings, for v1.** No model download or GPU, scores are explainable, and it reaches 100% hit@4 on the evaluation set. The `Retriever` sits behind one interface, so pgvector embeddings can replace it without touching the API.
- **Section-aware chunking with overlap.** A chunk never mixes two runbook sections, and each chunk keeps its "Document > Section" title for clearer citations.
- **Guardrail before generation.** If the best passage covers less than 40% of the question's key terms, the model is never called. This saves cost and prevents confident wrong answers.
- **Secrets stay out of code, images and Terraform state.** The API key is read from Secrets Manager at runtime by a role that can read that one secret only.

## Evaluation

`python -m eval.run_eval` runs 16 questions: 14 answerable and 2 deliberately off-topic.

| Metric | Extractive baseline |
|---|---|
| Retrieval hit@4 | 100% |
| Mean reciprocal rank | 1.00 |
| Answer contains the key fact | 86% |
| Off-topic questions correctly refused | 100% |

The extractive baseline picks whole sentences, so it sometimes misses a fact that sits in a neighbouring sentence. An LLM provider closes most of that gap: run `python -m eval.run_eval --provider anthropic` to compare.

## Run it

**Locally (no LLM needed)**

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
# open http://localhost:8000/docs
```

```bash
curl -s -X POST localhost:8000/ask -H 'content-type: application/json' \
  -d '{"question": "Terraform says error acquiring the state lock"}'
```

**With a local model (Docker + Ollama)**

```bash
docker compose up -d
docker compose exec ollama ollama pull llama3.2
```

**With Claude**

```bash
ant auth login            # or: export ANTHROPIC_API_KEY=...
KA_LLM_PROVIDER=anthropic uvicorn app.main:app
```

All settings are environment variables prefixed `KA_`. See [`.env.example`](.env.example).

## API

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/ask` | Question in, answer + sources + `grounded` flag + latency out |
| `GET` | `/search?q=` | Retrieval only, useful for debugging relevance |
| `POST` | `/documents` | Add a markdown document to the index at runtime |
| `GET` | `/health` | Liveness, chunk count and active provider |
| `GET` | `/docs` | Interactive OpenAPI (Swagger) documentation |

## Deploy to AWS

```bash
cd infra/terraform
terraform init
terraform apply -var-file=example.tfvars   # creates ECR, IAM roles, secret, App Runner
# build and push the image to the ecr_repository_url output, then App Runner deploys it
```

Outputs include the public `service_url`. Configure the S3 backend in `versions.tf` before using this in a shared account.

## Tests

```bash
pytest        # 19 tests: chunking, BM25 ranking, guardrail, API contract, error handling, eval gate
ruff check .
```

## Project layout

```
app/
  main.py            FastAPI routes and response models
  service.py         retrieval + guardrail + generation
  retrieval/         chunking and BM25 index
  llm/               extractive, Ollama and Claude answer generators
data/knowledge_base/ sample runbooks and FAQs (markdown)
eval/                question set and evaluation script
tests/               pytest suite
infra/terraform/     AWS App Runner, ECR, Secrets Manager, IAM
.github/workflows/   CI: lint, tests, eval, Docker build + Trivy, Terraform validate
```

## Roadmap

- pgvector embeddings with hybrid (BM25 + vector) ranking
- Streaming answers and a small web UI
- Ingest support tickets and Confluence pages
- LLM-graded answer evaluation alongside the keyword checks
- OpenTelemetry tracing for latency and token cost per request

The sample knowledge base is fictional and written for this project.
