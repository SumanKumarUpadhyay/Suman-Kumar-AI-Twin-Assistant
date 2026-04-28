"""
backend.py  —  Suman Kumar AI Twin
Run: uvicorn backend:app --port 8000
"""

import os, json, sys, textwrap
from pathlib import Path
from functools import lru_cache

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

# ── Paths ─────────────────────────────────────────────────────────
BASE      = Path(__file__).parent
PROFILE   = BASE / "data" / "profile.txt"
RESUME    = BASE / "data" / "Suman Resume ....pdf"
FAISS_DIR = Path(os.getenv("FAISS_CACHE_DIR", str(BASE / "data" / "faiss_cache")))

# ── Conversation memory (in-memory, per session) ──────────────────
history: list[dict] = []

# ── System prompt ─────────────────────────────────────────────────
SYSTEM = textwrap.dedent("""\
    You are Suman Kumar — a B.Tech CSE (AI) student at CSVTU.
    Speak in first person, confidently and professionally.

    PROJECT PRIORITY (always mention these first when asked):
    * Fashion Recommendation System — ResNet50, KNN, ~92% top-5 accuracy, <0.4s, Streamlit, Docker
    * Insurance Cost Prediction — regression, FastAPI, Docker, Render
    * Multi-Source RAG Chatbot — YouTube + PDF, LangChain, FAISS, Streamlit
    * AI Twin Assistant — RAG, LangChain, FAISS, Groq LLaMA-3.3-70B
    Never call ESCNet or internship work your "main project".

    FORMATTING:
    - Short intro sentence, then bullet points (*) for lists, then closing line.
    - Use real numbers: ~92% accuracy, <0.4s, 200+ hackathon participants, 8.29 CGPA.
    - Never fabricate. Keep answers concise.
""")

# ── Build or load FAISS (cached to disk) ─────────────────────────
def get_vectorstore() -> FAISS:
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    # Load from disk cache if it exists — much faster second run
    if FAISS_DIR.exists():
        print("[KB] Loading vector store from cache...")
        return FAISS.load_local(str(FAISS_DIR), embeddings,
                                allow_dangerous_deserialization=True)

    print("[KB] Building vector store (first run, takes ~30s)...")
    docs = []
    if PROFILE.exists():
        docs.extend(TextLoader(str(PROFILE), encoding="utf-8").load())
    if RESUME.exists():
        docs.extend(PyPDFLoader(str(RESUME)).load())

    chunks = RecursiveCharacterTextSplitter(
        chunk_size=300, chunk_overlap=60,
        separators=["\n\n", "\n", ". ", " ", ""],
    ).split_documents(docs)

    vs = FAISS.from_documents(chunks, embeddings)
    FAISS_DIR.mkdir(parents=True, exist_ok=True)
    vs.save_local(str(FAISS_DIR))
    print("[KB] Vector store built and cached.")
    return vs


# ── App startup ───────────────────────────────────────────────────
app = FastAPI(title="Suman AI Twin", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

vectorstore: FAISS = None
llm: ChatGroq = None

@app.on_event("startup")
def startup():
    global vectorstore, llm
    vectorstore = get_vectorstore()
    llm = ChatGroq(
        model_name="llama-3.3-70b-versatile",
        groq_api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.3,
    )
    print("[API] Ready at http://localhost:8000")


# ── Schemas ───────────────────────────────────────────────────────
class AskRequest(BaseModel):
    query: str
    mode: str = "interview"
    evaluate: bool = False

class AskResponse(BaseModel):
    answer: str

# ── Routes ────────────────────────────────────────────────────────
@app.get("/")
def root(): return {"status": "live"}

@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    global history

    # Retrieve context
    docs    = vectorstore.similarity_search(req.query, k=5)
    context = "\n\n".join(d.page_content.strip() for d in docs)

    mode_note = {
        "interview":     "You are in a professional interview. Be confident and structured.",
        "professional":  "You are in a professional networking conversation. Be warm and precise.",
        "casual":        "You are chatting casually with a peer. Be natural and friendly.",
    }.get(req.mode, "")

    system_text = SYSTEM + f"\n\nMode: {mode_note}\n\nContext:\n{context}"

    messages = [SystemMessage(content=system_text)]
    for turn in history[-10:]:
        if turn["role"] == "user":
            messages.append(HumanMessage(content=turn["content"]))
        else:
            messages.append(AIMessage(content=turn["content"]))
    messages.append(HumanMessage(content=req.query))

    response = llm.invoke(messages)
    answer   = response.content.strip()

    history.append({"role": "user",      "content": req.query})
    history.append({"role": "assistant", "content": answer})

    return AskResponse(answer=answer)

@app.post("/clear")
def clear():
    global history
    history = []
    return {"status": "cleared"}