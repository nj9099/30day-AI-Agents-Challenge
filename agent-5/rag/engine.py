
from rag import AnswerGenrator, ContextBuilder
from retriever import Retriever

class RagEnginer:
    def __init__(
        self,
        retriever: Retriever,
        context_builder: ContextBuilder,
        answer_generator: AnswerGenrator
    ) :
        self.retriever = retriever
        self.context_builder = context_builder
        self.answer_generator = answer_generator

    def ask(
        self,
        question: str,
        top_k = 3
    ):
        if not question.strip():
            raise ValueError("Question cannot be empty")

        # 1. Retrieve relevant document chunks
        retrieval_results = self.retriever.retrieve(
            query=question,
            top_k=top_k
        )

        # 2. Build context and source information
        context_data = self.context_builder.build_context(
            retrieval_results
        )

        context = context_data["context"]
        sources = context_data["sources"]

        # 3. Handle empty retrieval results
        if not context:
            return {
                "question": question,
                "answer": (
                    "I couldn't find relevant information "
                    "in the available documents."
                ),
                "sources": [],
                "status": "insufficient_evidence"
            }
        
        # Step 4: Assess whether the retrieved context supports the answer
        evidence_assessment = self.answer_generator.assess_evidence(
            question=question,
            context=context
        )

        # Step 5: Abstain if evidence is insufficient
        if not evidence_assessment["is_sufficient"]:
            return {
                "question": question,
                "answer": "I couldn't find sufficient evidence to answer this question from the available documents.",
                "sources": [],
                "status": "insufficient_evidence",
                "evidence_assessment": evidence_assessment
            }

        # 6. Generate an answer using the LLM
        answer = self.answer_generator.generate(
            question=question,
            context=context
        )

        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "status": "success",
            "evidence_assessment": evidence_assessment
        }