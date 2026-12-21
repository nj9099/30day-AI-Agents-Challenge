
import uuid
from pathlib import Path

from dotenv import load_dotenv

from embeddings.embedder import EmbeddingGenerator
from vector_store.chroma_store import ChromaStore
from document_registry.registry import DocumentRegistry
from indexing.pipeline import DocumentIndexer
from retriever.retriever import Retriever
from rag.context_builder import ContextBuilder
from rag.answer_generator import AnswerGenrator
from rag.engine import RagEnginer

from evaluation.dataset import EVALUATION_DATASET
from evaluation.evaluator import evaluate_retrieval


def main():

    # --------------------------------------------------
    # 1. PROJECT CONFIGURATION
    # --------------------------------------------------

    project_root = Path(__file__).resolve().parent.parent

    load_dotenv(project_root / ".env")

    # Create a unique directory for each demo execution.
    # This avoids Windows ChromaDB file-lock conflicts.
    demo_id = uuid.uuid4().hex

    base_path = (
        project_root
        / "data"
        / "demo_runs"
        / demo_id
    )

    base_path.mkdir(parents=True, exist_ok=True)

    print("\nAGENT 5: RAG & KNOWLEDGE RETRIEVAL")
    print("=" * 55)

    # --------------------------------------------------
    # 2. CREATE SAMPLE DOCUMENT
    # --------------------------------------------------

    handbook_content = """
# Employee Handbook

Employees are entitled to 12 weeks of paid parental
leave following the birth or adoption of a child.

Employees become eligible for health, dental, and
vision insurance after 30 days of employment.

Employees receive 15 days of paid annual vacation.
"""

    handbook_path = (
        project_root
        / "data"
        / "raw"
        / "hr"
        / "employee_handbook.md"
    )

    handbook_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    handbook_path.write_text(
        handbook_content,
        encoding="utf-8"
    )

    # --------------------------------------------------
    # 3. INITIALIZE COMPONENTS
    # --------------------------------------------------

    embedding_generator = EmbeddingGenerator()

    vector_store = ChromaStore(
        persist_directory=str(base_path / "chroma")
    )

    document_registry = DocumentRegistry(
        registry_path=str(base_path / "registry.json")
    )

    document_indexer = DocumentIndexer(
        embedding_generator=embedding_generator,
        vector_store=vector_store,
        document_registry=document_registry
    )

    retriever = Retriever(
        embedding_generator=embedding_generator,
        vector_store=vector_store,
        document_registry=document_registry
    )

    context_builder = ContextBuilder()

    answer_generator = AnswerGenrator()

    rag_engine = RagEnginer(
        retriever=retriever,
        context_builder=context_builder,
        answer_generator=answer_generator
    )

    # --------------------------------------------------
    # 4. INDEX DOCUMENT
    # --------------------------------------------------

    print("\nDOCUMENT INDEXING")
    print("-" * 55)

    indexing_result = document_indexer.index_file(
        file_path=str(handbook_path),
        metadata={"department": "HR"},
        chunk_size=200,
        # overlap=30
    )

    print(indexing_result)

    # --------------------------------------------------
    # 5. RETRIEVAL DISTANCE DIAGNOSTIC
    # --------------------------------------------------

    print("\nRETRIEVAL DISTANCE DIAGNOSTIC")
    print("-" * 55)

    diagnostic_questions = [
        item["question"]
        for item in EVALUATION_DATASET
    ]

    for question in diagnostic_questions:

        results = retriever.retrieve(
            query=question,
            top_k=2
        )

        print(f"\nQuestion: {question}")

        if not results:
            print("No retrieval results.")
            continue

        for result in results:

            print(
                f"Distance: {result['distance']:.4f} | "
                f"Content: {result['content'][:100]}"
            )

    # --------------------------------------------------
    # 6. RETRIEVAL EVALUATION
    # --------------------------------------------------

    print("\nRETRIEVAL EVALUATION")
    print("-" * 55)

    evaluation_results = evaluate_retrieval(
        retriever=retriever,
        dataset=EVALUATION_DATASET,
        k=3
    )

    print(
        f"Questions evaluated: "
        f"{evaluation_results['total_questions']}"
    )

    print(
        f"Answerable questions: "
        f"{evaluation_results['answerable_questions']}"
    )

    print(
        f"Unanswerable questions: "
        f"{evaluation_results['unanswerable_questions']}"
    )

    print(
        f"Hit@3: "
        f"{evaluation_results['average_hit_at_k']:.2f}"
    )

    print(
        f"Recall@3: "
        f"{evaluation_results['average_recall_at_k']:.2f}"
    )

    print(
        f"MRR@3: "
        f"{evaluation_results['mean_reciprocal_rank_at_k']:.2f}"
    )

    print("\nINDIVIDUAL EVALUATION RESULTS")

    for item in evaluation_results["individual_results"]:

        print(f"\nQuestion: {item['question']}")

        if item["answerable"]:

            print(f"Hit@3: {item['hit_at_k']:.2f}")
            print(f"Recall@3: {item['recall_at_k']:.2f}")
            print(f"MRR@3: {item['mrr_at_k']:.2f}")

            print(
                f"Relevant chunks: "
                f"{item['relevant_chunks_found']}/"
                f"{item['total_relevant_chunks']}"
            )

        else:

            print(item["note"])

   
    # --------------------------------------------------
    # 7. TEST ANSWER GENERATION AND ABSTENTION
    # --------------------------------------------------

    print("\nRAG QUESTION ANSWERING")
    print("-" * 55)

    test_questions = [
        {
            "question": (
                "How many weeks of paid parental leave "
                "do employees receive?"
            ),
            "expected": "SUPPORTED"
        },
        {
            "question": (
                "How many sick leave days do employees receive?"
            ),
            "expected": "UNSUPPORTED"
        },
        {
            "question": (
                "What is the company's remote work policy?"
            ),
            "expected": "UNSUPPORTED"
        }
    ]

    for test in test_questions:

        question = test["question"]

        rag_result = rag_engine.ask(
            question=question,
            top_k=3
        )

        print(f"\nQUESTION: {question}")
        print(f"EXPECTED: {test['expected']}")
        print(f"ACTUAL STATUS: {rag_result['status']}")
        print(
                f"EVIDENCE ASSESSMENT: "
                f"{rag_result['evidence_assessment']}"
            )
        print(f"ANSWER: {rag_result['answer']}")

        print("SOURCES:")

        for source in rag_result["sources"]:
            print(
                f"- {source['document_name']} "
                f"({source['version_id']})"
            )

    print("\n" + "=" * 55)
    print("AGENT 5 DEMO COMPLETED")


if __name__ == "__main__":
    main()
