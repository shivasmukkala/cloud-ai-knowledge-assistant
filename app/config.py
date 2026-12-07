"""Runtime settings, read from environment variables (or a .env file)."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="KA_", extra="ignore")

    # Where the markdown knowledge base lives.
    knowledge_base_dir: Path = Path(__file__).resolve().parent.parent / "data" / "knowledge_base"

    # Which answer generator to use: "extractive" (no LLM, works offline),
    # "ollama" (local model) or "anthropic" (Claude API).
    llm_provider: str = "extractive"

    # Retrieval tuning.
    chunk_size_words: int = 120
    chunk_overlap_words: int = 30
    top_k: int = 4
    # Below this BM25 score the assistant says it does not know instead of guessing.
    min_score: float = 1.0
    # Share of the question's key terms that must appear in at least one retrieved passage.
    min_query_coverage: float = 0.4

    # Ollama
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"

    # Anthropic (the API key is read by the SDK from ANTHROPIC_API_KEY)
    anthropic_model: str = "claude-opus-5-5"
    anthropic_effort: str = "low"


@lru_cache
def get_settings() -> Settings:
    return Settings()
