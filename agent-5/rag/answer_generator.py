import os
from dotenv import load_dotenv

from openai import OpenAI

load_dotenv()

class AnswerGenrator:
    def __init__(
        self,
        model = "gpt-4o",
        client = None
    ):
        self.model = model
        
        if client is not None:
            self.client = client
        else:
            if not os.getenv("OPENAI_API_KEY"):
                raise RuntimeError(
                    "OPENAI_API_KEY not found. Check your .env file."
                )
            self.client = OpenAI()

    def assess_evidence(self, question: str, context: str) -> dict:
        if not question.strip():
            raise ValueError("Question cannot be empty")

        if not context.strip():
            return {
                "is_sufficient": False,
                "reason": "No context was retrieved."
            }

        response = self.client.responses.create(
            model=self.model,
            instructions=(
                "You are an evidence assessment component in a RAG system. "
                "Determine whether the supplied context contains enough "
                "direct and relevant information to answer the question. "
                "Do not use outside knowledge or make assumptions. "
                "A topically related passage is not necessarily sufficient. "
                "Return your assessment in json format with exactly two fields: "
                '"is_sufficient" (boolean) and '
                '"reason" (short string).'
            ),
            input=(
                "Assess whether the retrieved context supports answering "
                "the question. Return the result as a JSON object containing "
                "exactly two fields: is_sufficient (boolean) and reason (string).\n\n"
                f"Question:\n{question}\n\n"
                f"Retrieved context:\n{context}"
            ),
            text={"format": {"type": "json_object"}}
        )

        import json
        result = json.loads(response.output_text)

        if not isinstance(result.get("is_sufficient"), bool):
            raise ValueError("Invalid evidence assessment response.")

        return {
            "is_sufficient": result["is_sufficient"],
            "reason": str(result.get("reason", ""))
        }

    def generate(self, question: str, context: str):
        if not question.strip():
            raise ValueError("Question cannot be empty")
        
        
        if not context.strip():
            raise ValueError("Question cannot be empty")
        
        response = self.client.responses.create(
            model=self.model,
            instructions=(
                "You are a helpful question-answering assistant. "
                "Answer using only the supplied context. "
                "Do not introduce facts that are not supported by the context. "
                "Cite supporting evidence using its source label, "
                "such as [Source 1]. "
                "If the context does not contain enough information, "
                "clearly state what cannot be determined."
            ),
            input=(
                f"Context=\n{context}\n"
                f"Question=\n{question}"
            )
        )

        return response.output_text