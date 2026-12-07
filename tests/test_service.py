from app.service import NO_ANSWER, KnowledgeService
from tests.conftest import FakeGenerator


def test_off_topic_question_is_refused_without_calling_the_llm(settings):
    fake = FakeGenerator()
    svc = KnowledgeService(settings, generator=fake)
    result = svc.ask("Who won the football match yesterday?")
    assert result.answer == NO_ANSWER
    assert result.grounded is False
    assert fake.calls == 0


def test_relevant_question_uses_generator_and_returns_sources(settings):
    fake = FakeGenerator()
    svc = KnowledgeService(settings, generator=fake)
    result = svc.ask("How do I roll back a Kubernetes deployment?")
    assert result.grounded
    assert fake.calls == 1
    assert result.sources[0].chunk.source == "runbooks/deployment-rollback.md"


def test_extractive_answer_cites_passages(service):
    result = service.ask("How do I roll back a Kubernetes deployment?")
    assert "rollout undo" in result.answer
    assert "[1]" in result.answer


def test_added_document_becomes_searchable(service):
    service.add_document(
        "faq/vpn.md", "# VPN\nConnect to the corporate VPN with the WireGuard profile."
    )
    assert service.search("wireguard vpn")[0].chunk.source == "faq/vpn.md"
