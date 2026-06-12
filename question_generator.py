import tempfile
import time
import json

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import ChatOllama, OllamaEmbeddings


def generate_questions(uploaded_pdf, difficulty, num_questions):

    start = time.time()

    # Save uploaded PDF
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_pdf.read())
        pdf_path = tmp.name

    # Load PDF
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()

    print("PDF Loaded:", round(time.time() - start, 2), "seconds")

    # Split PDF
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(docs)

    print("Chunks Created:", round(time.time() - start, 2), "seconds")

    # Embeddings
    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    # FAISS
    vectorstore = FAISS.from_documents(
        chunks,
        embeddings
    )

    print("Embeddings + FAISS:", round(time.time() - start, 2), "seconds")

    # Retriever
    retriever = vectorstore.as_retriever(
        search_kwargs={"k": 2}
    )

    retrieved_docs = retriever.invoke(
        "Generate MCQ questions"
    )

    context = "\n\n".join(
        [doc.page_content for doc in retrieved_docs]
    )

    # LLM
    llm = ChatOllama(
        model="gemma:2b",
        temperature=0
    )

    # Prompt
    prompt = f"""
You are an expert teacher.

Create exactly {num_questions} MCQs from the content below.

Difficulty Level: {difficulty}

Return ONLY valid JSON.

Example:

[
  {{
    "question": "What is Artificial Intelligence?",
    "options": [
      "Operating System",
      "Database",
      "Branch of Computer Science",
      "Programming Language"
    ],
    "answer": "Branch of Computer Science"
  }}
]

Rules:
- Exactly 4 options
- One correct answer
- No explanations
- No markdown
- No extra text
- Return only JSON array

Content:

{context}
"""

    response = llm.invoke(prompt)

    print("\nRAW RESPONSE:\n")
    print(response.content)

    try:

        content = response.content.strip()

        # Remove markdown wrappers if present
        content = content.replace("```json", "")
        content = content.replace("```", "")
        content = content.strip()

        questions = json.loads(content)

        print(
            "LLM Response:",
            round(time.time() - start, 2),
            "seconds"
        )

        return questions

    except Exception as e:

        print("JSON Parsing Error")
        print(e)

        return []