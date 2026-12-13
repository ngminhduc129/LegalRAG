"""Serve the frozen DOCX pipeline with a separately configured generator endpoint."""

import logging
import os
from contextlib import asynccontextmanager
from importlib.metadata import version
from pathlib import Path
from threading import Lock

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator

from .grounding import messages, public_source, screen
from .profile import read_demo_profile
from .runtime import load_runtime


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1)

    @field_validator("question")
    @classmethod
    def nonempty(cls, value):
        if not value.strip():
            raise ValueError("Question must contain text")
        return value


class GeneratorError(Exception):
    """Transport-level failure with enough context for the batch runner."""

    def __init__(self, code, status_code, *, http_status=None, retry_after=None,
                 observed_model=None, expected_model=None):
        super().__init__(code)
        self.code = code
        self.status_code = status_code
        self.http_status = http_status
        self.retry_after = retry_after
        self.observed_model = observed_model
        self.expected_model = expected_model
        self.headers = {"Retry-After": str(int(retry_after))} if retry_after is not None else None


def retry_after_seconds(value):
    if not value:
        return None
    try:
        seconds = float(value)
    except (TypeError, ValueError):
        return None
    return seconds if seconds >= 0 else None


class Generator:
    def __init__(self, profile):
        self.profile = profile
        self.model = os.getenv("GENERATOR_MODEL_ID") or profile["generator"]
        self.disable_reasoning = os.getenv("GENERATOR_DISABLE_REASONING", "").strip().lower() in {"1", "true", "yes"}
        url = os.getenv("GENERATOR_BASE_URL", "").rstrip("/")
        key = os.getenv("GENERATOR_API_KEY")
        self.client = httpx.Client(base_url=url + "/", headers={"Authorization": f"Bearer {key}"} if key else {},
                                   timeout=httpx.Timeout(90, connect=5)) if url else None

    def close(self):
        if self.client:
            self.client.close()

    def info(self):
        result = dict(status="unconfigured", model=self.model, revision="TBD", chat_template="TBD",
                      quantization="TBD", decoding="TBD", profile_model=self.profile["generator"],
                      substitute=self.model != self.profile["generator"])
        if self.client:
            try:
                response = self.client.get("models", timeout=3)
                response.raise_for_status()
                models = response.json()["data"]
                model = next((m for m in models if m["id"] == self.model), None)
                if model is None:
                    return dict(result, status="model_unavailable")
                result.update(status="available", model=model["id"])
                for key in ("revision", "chat_template", "quantization", "decoding"):
                    if model.get(key):
                        result[key] = model[key]
                if (not result["substitute"]
                        and result["revision"] not in ("TBD", self.profile["generator_revision"])):
                    result["status"] = "wrong_revision"
            except (httpx.HTTPError, KeyError, TypeError, ValueError):
                result["status"] = "unreachable"
        return result

    def generate(self, conversation):
        try:
            return self.complete(conversation)["content"]
        except GeneratorError as exc:
            raise HTTPException(exc.status_code, exc.code, headers=exc.headers) from exc

    def complete(self, conversation):
        """Return the content plus the response metadata needed for auditing."""
        if not self.client:
            raise GeneratorError("generator_unconfigured", 503)
        info = self.info()
        if info["status"] != "available":
            raise GeneratorError("generator_" + info["status"], 503)
        try:
            payload = {
                "model": self.model, "messages": conversation, "temperature": 0,
                "max_tokens": self.profile["max_new_tokens"], "seed": self.profile["seed"],
            }
            if self.disable_reasoning:
                payload["reasoning"] = {"enabled": False}
            response = self.client.post("chat/completions", json=payload)
            if response.status_code == 429:
                raise GeneratorError("generator_rate_limited", 429,
                                     http_status=response.status_code,
                                     retry_after=retry_after_seconds(response.headers.get("Retry-After")))
            response.raise_for_status()
            data = response.json()
            observed = data.get("model")
            if observed != self.model:
                raise GeneratorError("generator_model_mismatch", 502, http_status=response.status_code,
                                     observed_model=observed, expected_model=self.model)
            choice = data["choices"][0]
            content = choice["message"]["content"]
            if not isinstance(content, str):
                raise GeneratorError("generator_invalid_response", 502, http_status=response.status_code)
            return {
                "content": content,
                "response_model": observed,
                "response_id": data.get("id"),
                "finish_reason": choice.get("finish_reason"),
                "usage": data.get("usage"),
            }
        except GeneratorError:
            raise
        except httpx.TimeoutException as exc:
            raise GeneratorError("generator_timeout", 504) from exc
        except httpx.HTTPStatusError as exc:
            raise GeneratorError("generator_invalid_response", 502,
                                 http_status=exc.response.status_code) from exc
        except (httpx.HTTPError, ValueError, IndexError, TypeError, KeyError) as exc:
            raise GeneratorError("generator_invalid_response", 502) from exc


def create_app(loader=load_runtime, provider=Generator):
    profile = read_demo_profile()
    packages = {name: version(name) for name in ("torch", "transformers", "sentence-transformers", "numpy")}
    components = dict.fromkeys(("corpus", "index", "encoder", "verifier"), "pending")
    inference = Lock()

    @asynccontextmanager
    async def lifespan(app):
        app.state.generator = provider(profile)
        app.state.runtime = None
        try:
            app.state.runtime = loader(profile, components)
        except Exception as exc:
            failed = next((key for key, value in components.items() if value == "pending"), "runtime")
            components[failed] = "failed"
            logging.getLogger(__name__).exception("Failed to initialize %s (%s)", failed, type(exc).__name__)
        try:
            yield
        finally:
            app.state.generator.close()
            app.state.runtime = None

    app = FastAPI(title="Vietnamese Labor Law RAG", lifespan=lifespan)

    def search(question):
        if app.state.runtime is None:
            raise HTTPException(503, "local_pipeline_unavailable")
        with inference:
            return app.state.runtime.search(question)

    @app.get("/health/live")
    def live():
        return {"live": True}

    @app.get("/health/ready")
    def ready():
        available = app.state.runtime is not None
        return JSONResponse(status_code=200 if available else 503, content={
            "run_id": profile["run_id"], "ready": available,
            "run_mode": profile.get("run_mode"), "reproducible": profile.get("reproducible"),
            "components": components, "generator": app.state.generator.info(), "packages": packages,
        })

    @app.post("/v1/retrieve")
    def retrieve(request: Question):
        hits = search(request.question)
        return {"run_id": profile["run_id"], "hits": [
            dict(public_source(chunk), rank=i, source=f"S{i}", score=score, content=chunk["content"])
            for i, (chunk, score) in enumerate(hits, 1)]}

    @app.post("/v1/answer")
    def answer(request: Question):
        hits = search(request.question)
        chunks = [chunk for chunk, _ in hits]
        raw = app.state.generator.generate(messages(request.question, chunks, profile["prompt"]))
        with inference:
            result, _ = screen(raw, chunks, app.state.runtime.classify, profile["semantic_threshold"],
                               include_clause_intro=True)
        sources = [dict(public_source(chunk), source=f"S{i}", score=score, content=chunk["content"])
                   for i, (chunk, score) in enumerate(hits, 1)]
        return dict(result, run_id=profile["run_id"], sources=sources,
                    retrieved_chunk_ids=[c["chunk_id"] for c in chunks])

    static = Path(__file__).with_name("static")
    if static.is_dir():
        app.mount("/ui", StaticFiles(directory=static, html=True), name="ui")

        @app.get("/", include_in_schema=False)
        def index():
            return RedirectResponse("/ui/", status_code=307)

    return app


app = create_app()
