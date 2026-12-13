import ast
import hashlib
import json
import pickle
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import numpy as np
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from legal_rag.serving.api import Generator, GeneratorError, create_app
from legal_rag.serving.grounding import messages, screen
from legal_rag.serving.profile import from_lock, read_demo_profile, read_profile
from legal_rag.serving.runtime import Runtime, load_artifacts


PROFILE = read_profile()
ROOT = Path(__file__).resolve().parents[2]
QUOTE = "Đây là nội dung của nguồn thử nghiệm."


def chunk(number):
    return dict(chunk_id=f"c{number}", document_id=f"d{number}", document_name="Văn bản",
                document_number="VB", article="Điều 1", article_title="Tiêu đề", clause="2", point="a",
                content=QUOTE, status="repealed" if number == 1 else "unknown",
                effective_to=None, page_start=3, page_end=4,
                word_start={"file": "a.docx", "page": 3}, word_end={"file": "b.docx", "page": 1})


def test_locked_profile():
    path = ROOT / "output/diagnostics" / PROFILE["run_id"] / "lock.json"
    if not path.exists():
        pytest.skip("Research lock is external to the distribution")
    assert from_lock(json.loads(path.read_text(encoding="utf-8"))) == PROFILE


def test_evaluation_profile_matches_lock():
    run = ROOT / "output/diagnostics/docx_full_9f23cb"
    profile, lock = run / "profile.json", run / "lock.json"
    if not profile.exists() or not lock.exists():
        pytest.skip("Frozen Qwen evaluation artifacts are external to the distribution")
    assert read_profile(profile) == from_lock(json.loads(lock.read_text(encoding="utf-8")))


def test_generator_model_override(monkeypatch):
    monkeypatch.setenv("GENERATOR_BASE_URL", "http://example.invalid/v1")
    monkeypatch.setenv("GENERATOR_MODEL_ID", "example/override-model")
    monkeypatch.setenv("GENERATOR_DISABLE_REASONING", "1")
    remote = Generator(PROFILE)
    assert remote.model == "example/override-model"
    assert remote.disable_reasoning
    request = httpx.Request("GET", "http://example.invalid/models")
    remote.client.get = Mock(return_value=httpx.Response(200, request=request, json={"data": [
        {"id": remote.model, "revision": "endpoint-defined"}]}))
    info = remote.info()
    assert info["status"] == "available" and info["substitute"] is True
    assert info["model"] == remote.model and info["revision"] == "endpoint-defined"
    remote.client.post = Mock(return_value=httpx.Response(200, request=request, json={
        "model": remote.model, "choices": [{"message": {"content": '{"claims":[]}'}}]}))
    assert remote.generate([]) == '{"claims":[]}'
    sent = remote.client.post.call_args.kwargs["json"]
    assert sent["model"] == remote.model and sent["reasoning"] == {"enabled": False}


def generator_with_post(monkeypatch, response):
    monkeypatch.setenv("GENERATOR_BASE_URL", "http://example.invalid/v1")
    remote = Generator(PROFILE)
    monkeypatch.setattr(remote, "info", lambda: {"status": "available"})
    remote.client.post = Mock(return_value=response)
    return remote


def test_complete_returns_response_metadata(monkeypatch):
    request = httpx.Request("POST", "http://example.invalid/v1/chat/completions")
    remote = generator_with_post(monkeypatch, httpx.Response(200, request=request, json={
        "id": "gen-123", "model": PROFILE["generator"],
        "choices": [{"message": {"content": '{"claims":[]}'}, "finish_reason": "stop"}],
        "usage": {"total_tokens": 12}}))
    result = remote.complete([])
    assert result["content"] == '{"claims":[]}'
    assert result["response_model"] == PROFILE["generator"]
    assert result["response_id"] == "gen-123"
    assert result["finish_reason"] == "stop"
    assert result["usage"] == {"total_tokens": 12}
    assert remote.generate([]) == '{"claims":[]}'


def test_empty_content_is_not_a_transport_error(monkeypatch):
    request = httpx.Request("POST", "http://example.invalid/v1/chat/completions")
    remote = generator_with_post(monkeypatch, httpx.Response(200, request=request, json={
        "model": PROFILE["generator"],
        "choices": [{"message": {"content": ""}, "finish_reason": "length"}]}))
    assert remote.complete([])["content"] == ""
    assert remote.complete([])["finish_reason"] == "length"


def test_rate_limit_carries_retry_after(monkeypatch):
    request = httpx.Request("POST", "http://example.invalid/v1/chat/completions")
    remote = generator_with_post(monkeypatch, httpx.Response(
        429, request=request, headers={"Retry-After": "17"}))
    with pytest.raises(GeneratorError) as caught:
        remote.complete([])
    assert caught.value.code == "generator_rate_limited"
    assert caught.value.status_code == 429 and caught.value.retry_after == 17.0
    with pytest.raises(HTTPException) as http:
        remote.generate([])
    assert http.value.status_code == 429 and http.value.detail == "generator_rate_limited"
    assert http.value.headers["Retry-After"] == "17"


def test_model_mismatch_is_not_retried_by_serving(monkeypatch):
    request = httpx.Request("POST", "http://example.invalid/v1/chat/completions")
    remote = generator_with_post(monkeypatch, httpx.Response(200, request=request, json={
        "model": "other/model", "choices": [{"message": {"content": '{"claims":[]}'}}]}))
    with pytest.raises(GeneratorError) as caught:
        remote.complete([])
    assert caught.value.code == "generator_model_mismatch"
    assert caught.value.observed_model == "other/model"
    assert caught.value.expected_model == PROFILE["generator"]
    with pytest.raises(HTTPException) as http:
        remote.generate([])
    assert http.value.status_code == 502 and http.value.detail == "generator_model_mismatch"


def test_generator_defaults(monkeypatch):
    monkeypatch.delenv("GENERATOR_MODEL_ID", raising=False)
    monkeypatch.delenv("GENERATOR_DISABLE_REASONING", raising=False)
    remote = Generator(PROFILE)
    assert remote.model == PROFILE["generator"]
    assert remote.disable_reasoning is False


def test_messages_match_frozen_runner():
    path = ROOT / "output/diagnostics" / PROFILE["run_id"] / "generate.py"
    if not path.exists():
        pytest.skip("Frozen Colab runner is an external reference")
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PROFILE["runner_sha256"]
    functions = [node for node in ast.parse(raw).body
                 if isinstance(node, ast.FunctionDef) and node.name in {"rendered_body", "messages"}]
    chunks = [chunk(i) for i in range(1, 6)]
    inputs = {c["chunk_id"]:c for c in chunks}
    scope = {"inputs": {"chunks": inputs}, "use_parent": False, "system": PROFILE["prompt"]}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), scope)
    expected = scope["messages"]({"chunk_ids":list(inputs), "question":"Câu hỏi"})
    assert messages("Câu hỏi", chunks, PROFILE["prompt"]) == expected


def test_artifact_integrity(tmp_path, monkeypatch):
    corpus = tmp_path / "rows.jsonl"
    index = tmp_path / "index.pkl"
    chunks = [chunk(i) for i in range(5)]
    corpus.write_text("\n".join(json.dumps(c) for c in chunks), encoding="utf-8")
    index.write_bytes(pickle.dumps({"doc_ids": ["wrong"], "embeddings": np.ones((5, 1))}))
    config = dict(PROFILE, corpus_sha256=hashlib.sha256(corpus.read_bytes()).hexdigest(),
                  index_sha256=hashlib.sha256(index.read_bytes()).hexdigest())
    with pytest.raises(ValueError, match="ordered corpus"):
        load_artifacts(config, corpus, index, {})
    deserialize = Mock(side_effect=AssertionError)
    monkeypatch.setattr(pickle, "load", deserialize)
    for key in ("index_sha256", "corpus_sha256"):
        with pytest.raises(ValueError, match="SHA-256"):
            load_artifacts({**config, key: "wrong"}, corpus, index, {})
    deserialize.assert_not_called()


@pytest.mark.parametrize("newline", [b"\n", b"\r\n"])
def test_frozen_corpus_checkout(tmp_path, newline):
    rows = [chunk(i) for i in range(5)]
    lines = [json.dumps(row).encode("utf-8") for row in rows] + [b""]
    corpus = tmp_path / "corpus.jsonl"
    corpus.write_bytes(newline.join(lines))
    index = tmp_path / "index.pkl"
    index.write_bytes(pickle.dumps({"doc_ids": [row["chunk_id"] for row in rows],
                                    "embeddings": np.ones((5, 1))}))
    config = dict(PROFILE, corpus_sha256=hashlib.sha256(b"\r\n".join(lines)).hexdigest(),
                  index_sha256=hashlib.sha256(index.read_bytes()).hexdigest())
    assert load_artifacts(config, corpus, index, {})[0] == rows
    corpus.write_bytes(b" " + newline.join(lines))
    with pytest.raises(ValueError, match="SHA-256"):
        load_artifacts(config, corpus, index, {})


def test_demo_verifies_point_with_its_retrieved_clause_intro():
    intro = dict(chunk(1), chunk_type="clause_intro", content="Điều kiện áp dụng như sau:")
    point = dict(chunk(2), document_id=intro["document_id"], chunk_type="point",
                 parent_id=intro["chunk_id"])
    raw = json.dumps({"claims": [dict(text="Nhận định", source="S2",
                                     document_id=point["document_id"], quote=QUOTE)]})
    def classify(rows):
        return [dict(entailment=0.99, neutral=0.01, contradiction=0)
                if row["quote"] == intro["content"] + "\n" + QUOTE
                else dict(entailment=0.01, neutral=0.99, contradiction=0) for row in rows]

    result, _ = screen(raw, [intro, point], classify, 0.8, include_clause_intro=True)
    assert result["claims"][0]["clause_intro"]["source"] == "S1"
    assert result["claims"][0]["quote"] == QUOTE
    unrelated = dict(intro, chunk_id="different")
    result, _ = screen(raw, [unrelated, point], classify, 0.8, include_clause_intro=True)
    assert not result["claims"]


def test_stable_top_five():
    runtime = Runtime(PROFILE, list(range(6)), np.ones((6, 1)), Mock(), None,
                      SimpleNamespace(config=SimpleNamespace(id2label={0:"entailment",1:"neutral",2:"contradiction"})))
    runtime.encoder.encode.return_value = np.ones((1, 1))
    assert [doc for doc, _ in runtime.search("q")] == list(range(5))


def test_http_and_evidence(monkeypatch):
    chunks = [chunk(i) for i in range(1, 6)]
    runtime = Mock()
    runtime.search.return_value = [(c, 0.5) for c in chunks]
    runtime.classify.return_value = [{"entailment": 0.8, "neutral": 0.2, "contradiction": 0}]
    llm = Mock()
    llm.info.return_value = {"status": "available"}
    claim = dict(text="Nhận định", source="S1", document_id="d1", quote=QUOTE)
    llm.generate.return_value = json.dumps({"claims": [claim, dict(claim, document_id="d2")]})
    with TestClient(create_app(lambda *_: runtime, lambda _: llm)) as client:
        request = {"question": "Câu hỏi"}
        hits = client.post("/v1/retrieve", json=request).json()["hits"]
        answer = client.post("/v1/answer", json=request).json()
        assert [h["chunk_id"] for h in hits] == answer["retrieved_chunk_ids"]
        assert [s["chunk_id"] for s in answer["sources"]] == answer["retrieved_chunk_ids"]
        assert answer["sources"][0]["source"] == "S1"
        assert answer["sources"][0]["score"] == 0.5
        assert answer["sources"][0]["content"] == QUOTE
        assert answer["claims"][0]["location"]["word_end"]["file"] == "b.docx"
        assert len(answer["claims"]) == 1 and "hết hiệu lực" in answer["answer"]
        assert hits[1]["validity"] == "Chưa xác minh"
        llm.generate.assert_called_once_with(messages("Câu hỏi", chunks, read_demo_profile()["prompt"]))
        llm.generate.return_value = "malformed"
        assert client.post("/v1/answer", json=request).json()["status"] == "invalid_json"
        llm.generate.return_value = '{"claims":[]}'
        assert client.post("/v1/answer", json=request).json()["status"] == "insufficient_evidence"
        assert client.post("/v1/retrieve", json={"question":" "}).status_code == 422
    monkeypatch.setenv("GENERATOR_BASE_URL", "http://example.invalid/v1")
    remote = Generator(PROFILE)
    monkeypatch.setattr(remote, "info", lambda: {"status":"available"})
    monkeypatch.setattr(remote.client, "post", Mock(side_effect=httpx.ReadTimeout("unit")))
    with TestClient(create_app(lambda *_: runtime, lambda _: remote)) as client:
        assert client.post("/v1/answer", json=request).status_code == 504
        assert client.post("/v1/retrieve", json=request).status_code == 200


def test_health_reports_generator_profile():
    runtime = Mock()
    llm = Mock()
    llm.info.return_value = {"status": "available", "substitute": False}
    with TestClient(create_app(lambda *_: runtime, lambda _: llm)) as client:
        data = client.get("/health/ready").json()
        assert data["run_id"] == read_demo_profile()["run_id"] != PROFILE["run_id"]
        assert data["run_mode"] == "exploratory" and data["reproducible"] is False
        assert data["generator"]["substitute"] is False
        assert "qwen" not in data


def test_ui_is_served():
    runtime = Mock()
    llm = Mock()
    llm.info.return_value = {"status": "available"}
    with TestClient(create_app(lambda *_: runtime, lambda _: llm)) as client:
        redirect = client.get("/", follow_redirects=False)
        assert redirect.status_code == 307 and redirect.headers["location"] == "/ui/"
        page = client.get("/ui/")
        assert page.status_code == 200
        assert "Trợ lý pháp luật lao động" in page.text
        assert client.get("/ui/app.js").status_code == 200
        assert client.get("/ui/styles.css").status_code == 200


def test_unready():
    def fail(profile, status):
        raise ValueError("checksum")

    with TestClient(create_app(fail)) as client:
        assert client.get("/health/live").status_code == 200
        assert client.get("/health/ready").status_code == 503
        assert client.post("/v1/retrieve", json={"question": "q"}).status_code == 503


@pytest.mark.parametrize("source,doc,quote,expected", [
    ("S6", "d1", QUOTE, "source_outside_context"), ("S1", "d2", QUOTE, "wrong_document"),
    ("S1", "d1", "nội dung", "quote_unverified"), ("S1", "d1", QUOTE, "automated_contradiction"),
])
def test_rejected_claims(source, doc, quote, expected):
    raw = json.dumps({"claims":[dict(text="test", source=source, document_id=doc, quote=quote)]})
    result, audit = screen(raw, [chunk(1)], lambda _: [{"contradiction": 1.0}], 0.8)
    assert audit[0]["status"] == expected
    assert result["status"] == "insufficient_evidence"
