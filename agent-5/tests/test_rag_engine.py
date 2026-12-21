
from types import SimpleNamespace

import pytest

from rag import AnswerGenrator
from rag import RagEnginer


class FakeOpenAIClient:
    def __init__(self, output_text):
        self.output_text = output_text
        self.responses = self
        self.last_request = None

    def create(self, **kwargs):
        self.last_request = kwargs
        return SimpleNamespace(output_text=self.output_text)


def test_answer_generator():
    fake_client = FakeOpenAIClient(
        "Employees receive 12 weeks of paid parental leave. [Source 1]"
    )

    generator = AnswerGenrator(
        model="test-model",
        client=fake_client
    )

    answer = generator.generate(
        question="What is the parental leave policy?",
        context="[Source 1]\nEmployees receive 12 weeks of paid parental leave."
    )

    assert "12 weeks" in answer
    assert "[Source 1]" in answer
    assert fake_client.last_request["model"] == "test-model"


def test_rag_engine_generates_answer():
    class FakeRetriever:
        def retrieve(self, query, top_k):
            return [{"content": "Employees receive 12 weeks of paid leave."}]

    class FakeContextBuilder:
        def build_context(self, results):
            return {
                "context": "[Source 1]\nEmployees receive 12 weeks of paid leave.",
                "sources": [{"document_name": "employee_handbook.md"}]
            }

    class FakeAnswerGenerator:
        
        def generate(self, question, context):
            return "Employees receive 12 weeks of paid leave. [Source 1]"
        
        def assess_evidence(self, question: str, context: str) -> dict:
            if not question.strip():
                raise ValueError("Question cannot be empty")

            is_sufficient = (
                bool(context.strip())
                and getattr(self, "is_sufficient", True)
            )

            return {
                "is_sufficient": is_sufficient,
                "reason": (
                    "Fake evidence assessment: sufficient context."
                    if is_sufficient
                    else "Fake evidence assessment: insufficient context."
                )
            }


    engine = RagEnginer(
        retriever=FakeRetriever(),
        context_builder=FakeContextBuilder(),
        answer_generator=FakeAnswerGenerator()
    )

    result = engine.ask("What is the parental leave policy?")

    assert result["status"] == "success"
    assert "12 weeks" in result["answer"]
    assert len(result["sources"]) == 1


def test_rag_engine_handles_empty_retrieval():
    class FakeRetriever:
        def retrieve(self, query, top_k):
            return []

    class FakeContextBuilder:
        def build_context(self, results):
            return {"context": "", "sources": []}

    class FakeAnswerGenerator:
        def generate(self, question, context):
            pytest.fail("LLM should not be called without context")

    engine = RagEnginer(
        retriever=FakeRetriever(),
        context_builder=FakeContextBuilder(),
        answer_generator=FakeAnswerGenerator()
    )

    result = engine.ask("What is the parental leave policy?")

    assert result["status"] == "insufficient_evidence"
    assert result["sources"] == []
    assert "couldn't find relevant information" in result["answer"]
