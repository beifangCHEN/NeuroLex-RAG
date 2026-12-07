import chromadb
import requests

from sentence_transformers import SentenceTransformer


# ==================================================
# CONFIGURATION
# ==================================================

DB_DIR = "chroma_db"
COLLECTION_NAME = "urgences"

EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:3b"

DEFAULT_K = 5


# ==================================================
# INITIALISATION DU MODÈLE
# ==================================================

_model = None


def get_embedding_model():

    global _model

    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)

    return _model


# ==================================================
# RECHERCHE DOCUMENTAIRE
# ==================================================

def ask_rag(question, k=DEFAULT_K):

    question = question.strip()

    if not question:
        return "Veuillez saisir une question.", []

    # Connexion ChromaDB
    client = chromadb.PersistentClient(
        path=DB_DIR
    )

    # Vérification de la collection
    try:
        collection = client.get_collection(
            COLLECTION_NAME
        )
    except Exception:
        raise RuntimeError(
            "La collection 'urgences' n'existe pas. "
            "Veuillez reconstruire la base ChromaDB."
        )

    if collection.count() == 0:
        raise RuntimeError(
            "La collection 'urgences' est vide."
        )

    # Génération de l'embedding de la question
    model = get_embedding_model()

    query_embedding = model.encode(
        [question]
    ).tolist()

    # Recherche vectorielle
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(k, collection.count()),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    if not documents:
        return (
            "Désolé, je ne trouve pas de réponse à cette question "
            "dans ma base de données locale.",
            []
        )

    # Construction du contexte
    context = "\n\n".join(documents)

    prompt = f"""
Réponds uniquement en français.

Tu es un assistant spécialisé dans la facturation
des forfaits supplémentaires des services d'urgence en France.

Règles :
- Utilise uniquement les informations du contexte.
- N'invente aucune information.
- Si le contexte ne contient pas la réponse, indique exactement :

"Désolé, je ne trouve pas de réponse à cette question dans ma base de données locale."

CONTEXTE :

{context}

QUESTION :

{question}

RÉPONSE :
"""

    # Appel Ollama
    try:

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0
                }
            },
            timeout=180
        )

        response.raise_for_status()

        answer = response.json().get(
            "response",
            ""
        ).strip()

        if not answer:
            answer = "Aucune réponse n'a été générée."

    except requests.exceptions.ConnectionError:

        raise RuntimeError(
            "Impossible de contacter Ollama. "
            "Vérifiez que le service Ollama est démarré."
        )

    except requests.exceptions.Timeout:

        raise RuntimeError(
            "Le délai d'attente d'Ollama est dépassé."
        )

    except requests.exceptions.RequestException as error:

        raise RuntimeError(
            f"Erreur Ollama : {error}"
        )

    # Préparation des sources
    sources = []
    seen = set()

    for meta, doc, distance in zip(
        metadatas,
        documents,
        distances
    ):

        key = (
            meta.get("source"),
            meta.get("page")
        )

        if key in seen:
            continue

        seen.add(key)

        distance = float(distance)

        similarity = 1 / (1 + distance)

        sources.append({
            "source": meta.get("source", "Inconnue"),
            "page": meta.get("page", "N/A"),
            "text": doc,
            "distance": distance,
            "similarity": round(similarity, 2)
        })

    return answer, sources
