
def evaluate_retrieval(retriever, dataset: list[dict], k: int = 3) -> dict:
    if k <= 0:
        raise ValueError("k must be greater than zero")

    if not dataset:
        raise ValueError("Evaluation dataset cannot be empty")

    results = []
    answerable_results = []
    unanswerable_results = []

    total_chunks = retriever.vector_store.count()

    for item in dataset:
        question = item["question"]
        expected_terms = [
            term.lower() for term in item["expected_terms"]
        ]

        answerable = bool(expected_terms)

        retrieved = (
            retriever.retrieve(query=question, top_k=total_chunks)
            if total_chunks > 0 else []
        )

        relevant_ranks = []

        for rank, result in enumerate(retrieved, start=1):
            content = result["content"].lower()

            if answerable and any(
                term in content for term in expected_terms
            ):
                relevant_ranks.append(rank)

        top_k_ranks = [
            rank for rank in relevant_ranks if rank <= k
        ]

        if answerable:
            hit_at_k = 1.0 if top_k_ranks else 0.0

            recall_at_k = (
                len(top_k_ranks) / len(relevant_ranks)
                if relevant_ranks else 0.0
            )

            mrr_at_k = (
                1.0 / top_k_ranks[0]
                if top_k_ranks else 0.0
            )

            item_result = {
                "question": question,
                "answerable": True,
                "hit_at_k": hit_at_k,
                "recall_at_k": recall_at_k,
                "mrr_at_k": mrr_at_k,
                "relevant_chunks_found": len(top_k_ranks),
                "total_relevant_chunks": len(relevant_ranks)
            }

            answerable_results.append(item_result)

        else:
            item_result = {
                "question": question,
                "answerable": False,
                "note": "Retrieval abstention is not evaluated by this metric."
            }

            unanswerable_results.append(item_result)

        results.append(item_result)

    def average_metric(items, metric):
        if not items:
            return 0.0

        return sum(item[metric] for item in items) / len(items)

    return {
        "k": k,
        "total_questions": len(dataset),
        "answerable_questions": len(answerable_results),
        "unanswerable_questions": len(unanswerable_results),

        "average_hit_at_k": average_metric(
            answerable_results, "hit_at_k"
        ),
        "average_recall_at_k": average_metric(
            answerable_results, "recall_at_k"
        ),
        "mean_reciprocal_rank_at_k": average_metric(
            answerable_results, "mrr_at_k"
        ),

        "individual_results": results
    }
