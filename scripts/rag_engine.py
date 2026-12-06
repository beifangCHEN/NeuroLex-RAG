import chromadb
import requests


def ask_rag(question):

    client = chromadb.PersistentClient(
        path="chroma_db"
    )

    collection = client.get_collection(
        "urgences"
    )

    results = collection.query(
        query_texts=[question],
        n_results=5
    )

    context = "\n".join(
        results["documents"][0]
    )

    prompt = f"""
Réponds uniquement en français.

Tu es un assistant spécialisé
dans la facturation des urgences hospitalières.

Utilise uniquement le contexte fourni.

Si aucune réponse n'est trouvée :

"Désolé, je ne trouve pas de réponse à cette question dans ma base de données locale."

CONTEXTE :

{context}

QUESTION :

{question}
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "qwen2.5:3b",
            "prompt": prompt,
            "stream": False
        }
    )

    answer = response.json()["response"]

    sources = []
    seen = set()

    for meta, doc in zip(
        results["metadatas"][0],
        results["documents"][0]
    ):

        key = (
            meta["source"],
            meta["page"]
        )

        if key not in seen:

            seen.add(key)

            sources.append(
                {
                    "source": meta["source"],
                    "page": meta["page"],
                    "text": doc
                }
            )

    return answer, sources