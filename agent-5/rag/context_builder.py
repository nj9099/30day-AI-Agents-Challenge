
class ContextBuilder:
    def build_context(self, retrieval_results: list[dict]) -> dict:
        if not retrieval_results:
            return {"context": "", "sources": []}

        context_parts = []
        sources = []
        seen_document_versions = set()

        for index, result in enumerate(retrieval_results, start=1):
            document = result.get("document")

            if not document:
                continue

            # Preserve every retrieved chunk in the context.
            context_parts.append(
                f"""
[Source {index}]
Document: {document["document_name"]}
Source path: {document["source"]}

Content:
{result["content"]}
"""
            )

            # Add each document version to the source list only once.
            document_version_key = (
                document["document_id"],
                document["version_id"]
            )



            if document_version_key not in seen_document_versions:
                seen_document_versions.add(document_version_key)

                sources.append({
                    "source_id": len(sources) + 1,
                    "document_id": document["document_id"],
                    "version_id": document["version_id"],
                    "document_name": document["document_name"],
                    "source": document["source"],
                    "metadata": document.get("metadata", {})
                })

        return {
            "context": "\n".join(context_parts).strip(),
            "sources": sources
        }
