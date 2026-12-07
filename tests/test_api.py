def test_health(client):
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["chunks"] > 0


def test_ask_returns_answer_with_sources(client):
    resp = client.post("/ask", json={"question": "Terraform says error acquiring the state lock"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["grounded"] is True
    assert "force-unlock" in body["answer"]
    assert body["sources"][0]["source"] == "runbooks/terraform-state-lock.md"


def test_ask_validates_input(client):
    assert client.post("/ask", json={"question": ""}).status_code == 422
    assert client.post("/ask", json={"question": "valid question", "top_k": 50}).status_code == 422


def test_ask_returns_502_when_llm_fails(client, service):
    class Broken:
        name = "broken"

        def generate(self, question, passages):
            raise TimeoutError("model down")

    service.generator = Broken()
    resp = client.post("/ask", json={"question": "How do I roll back a deployment?"})
    assert resp.status_code == 502


def test_add_document_then_search(client):
    resp = client.post(
        "/documents", json={"source": "faq/vpn.md", "content": "# VPN\nUse the WireGuard profile."}
    )
    assert resp.status_code == 201
    results = client.get("/search", params={"q": "wireguard"}).json()
    assert results[0]["source"] == "faq/vpn.md"


def test_openapi_docs_available(client):
    assert client.get("/docs").status_code == 200
