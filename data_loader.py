
from llama_index.readers.file import PDFReader
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from dotenv import load_dotenv

load_dotenv()

# Google Gemini embedding model
EMBED_MODEL = "gemini-embedding-001"
EMBED_DIM = 3072

embed_model = GoogleGenAIEmbedding(
    model_name=EMBED_MODEL
)

splitter = SentenceSplitter(
    chunk_size=1000,
    chunk_overlap=200
)


def load_and_chunk_pdf(path: str):
    docs = PDFReader().load_data(file=path)

    texts = [d.text for d in docs if getattr(d, "text", None)]

    chunks = []

    for t in texts:
        chunks.extend(splitter.split_text(t))

    return chunks


def embed_texts(texts: list[str]) -> list[list[float]]:
    embeddings = embed_model.get_text_embedding_batch(texts)

    return embeddings
