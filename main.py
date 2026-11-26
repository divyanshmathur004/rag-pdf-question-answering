import logging
from fastapi import FastAPI
import inngest
import inngest.fast_api
from inngest.experimental import ai
from dotenv import load_dotenv
import uuid
import os
import datetime
from data_loader import load_and_chunk_pdf, embed_texts
from vector_db import QdrantStorage
from custom_types import RAQQueryResult, RAGSearchResult, RAGUpsertResult, RAGChunkAndSrc

load_dotenv()



IS_PRODUCTION = os.getenv(
    "INNGEST_PRODUCTION", "false"
).lower() == "true"

inngest_client = inngest.Inngest(
    app_id="rag_app",
    logger=logging.getLogger("uvicorn"),
    is_production=IS_PRODUCTION,
    serializer=inngest.PydanticSerializer()
)

@inngest_client.create_function(
    fn_id="RAG: Ingest PDF",
    trigger=inngest.TriggerEvent(event="rag/ingest_pdf"),
    throttle=inngest.Throttle(
        limit=2,period=datetime.timedelta(minutes=1)
    ),
    rate_limit=inngest.RateLimit(
        limit=1,
        period=datetime.timedelta(hours=4),
        key="event.data.session_id + ':' + event.data.source_id",
  ),
)



async def rag_ingest_pdf(ctx: inngest.Context):

    session_id = ctx.event.data["session_id"]

    def _load(ctx: inngest.Context) -> RAGChunkAndSrc:

        source_id = ctx.event.data["source_id"]

        chunks = ctx.event.data.get("chunks")

        if chunks is None:
            if IS_PRODUCTION:
                raise ValueError(
                    "Cloud ingestion requires text chunks."
                )

            pdf_path = ctx.event.data["pdf_path"]
            chunks = load_and_chunk_pdf(pdf_path)

        if not chunks:
            raise ValueError("No readable text found in PDF.")

        return RAGChunkAndSrc(
            chunks=chunks,
            source_id=source_id
        )

    def _upsert(
        chunks_and_src: RAGChunkAndSrc
    ) -> RAGUpsertResult:

        chunks = chunks_and_src.chunks
        source_id = chunks_and_src.source_id

        vecs = embed_texts(chunks)

        ids = [
            str(uuid.uuid5(
                uuid.NAMESPACE_URL,
                f"{session_id}:{source_id}:{i}"
            ))
            for i in range(len(chunks))
        ]

        payloads = [
            {
                "source": source_id,
                "text": chunks[i],
                "session_id": session_id
            }
            for i in range(len(chunks))
        ]

        QdrantStorage().upsert(ids, vecs, payloads)

        return RAGUpsertResult(ingested=len(chunks))

    chunks_and_src = await ctx.step.run(
        "load-and-chunk",
        lambda: _load(ctx),
        output_type=RAGChunkAndSrc
    )

    ingested = await ctx.step.run(
        "embed-and-upsert",
        lambda: _upsert(chunks_and_src),
        output_type=RAGUpsertResult
    )

    return ingested.model_dump()


@inngest_client.create_function(
    fn_id="RAG: Query PDF",
    trigger=inngest.TriggerEvent(event="rag/query_pdf_ai")
)


async def rag_query_pdf_ai(ctx: inngest.Context):

    session_id = ctx.event.data["session_id"]

    def _search(
        question: str,
        top_k: int = 5
    ) -> RAGSearchResult:

        query_vec = embed_texts([question])[0]

        store = QdrantStorage()

        found = store.search(
            query_vec,
            top_k,
            session_id=session_id
        )

        return RAGSearchResult(
            contexts=found["contexts"],
            sources=found["sources"]
        )

    question = ctx.event.data["question"]

    top_k = max(
        1, min(20, int(ctx.event.data.get("top_k", 5)))
    )

    found = await ctx.step.run(
        "embed-and-search",
        lambda: _search(question, top_k),
        output_type=RAGSearchResult
    )

    if not found.contexts:
        return {
            "answer": (
                "No indexed document content was found "
                "in your workspace. Please index a PDF first."
            ),
            "sources": [],
            "num_contexts": 0
        }


    context_block = "\n\n".join(f"- {c}" for c in found.contexts)
    user_content = (
        "Use the following context to answer the question.\n\n"
        f"Context:\n{context_block}\n\n"
        f"Question: {question}\n"
        "Answer concisely using the context above."
    )

    adapter = ai.openai.Adapter(
        auth_key=os.getenv("GOOGLE_API_KEY"),
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    )

    res = await ctx.step.ai.infer(
        "llm-answer",
        adapter=adapter,
        body={
            "max_tokens": 1024,
            "temperature": 0.2,
            "messages": [
                {
                    "role": "system",
                    "content": "You answer questions using only the provided context."
                },
                {
                    "role": "user",
                    "content": user_content
                }
            ]
        }
    )

    answer = res["choices"][0]["message"]["content"].strip()

    return {
        "answer": answer,
        "sources": [
            os.path.basename(source)
            for source in found.sources
        ],
        "num_contexts": len(found.contexts)
    }



app = FastAPI()
@app.get("/health")
def health_check():
    return {"status": "healthy"}
inngest.fast_api.serve(app, inngest_client, [rag_ingest_pdf, rag_query_pdf_ai])