import os
import json
import chromadb

DB_DIR = "chroma_db"
INPUT_DIR = "output/embeddings"
COLLECTION_NAME = "urgences"

if not os.path.isdir(INPUT_DIR):
    raise FileNotFoundError(
        f"Dossier introuvable : {INPUT_DIR}. "
        "Exécutez d'abord embeddings.py."
    )

client = chromadb.PersistentClient(path=DB_DIR)

# Supprimer l'ancienne collection pour reconstruire la base
try:
    client.delete_collection(COLLECTION_NAME)
except Exception:
    pass

collection = client.create_collection(
    name=COLLECTION_NAME
)

files = sorted(
    f for f in os.listdir(INPUT_DIR)
    if f.endswith(".json")
)

if not files:
    raise RuntimeError("Aucun fichier d'embeddings trouvé.")

for file in files:

    path = os.path.join(INPUT_DIR, file)

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    chunks = data["chunks"]
    embeddings = data["embeddings"]

    if len(chunks) != len(embeddings):
        raise ValueError(f"Nombre d'embeddings incorrect : {file}")

    ids = []
    docs = []
    metadatas = []

    for i, chunk in enumerate(chunks):

        ids.append(
            f"{file}_{chunk['source']}_{chunk['page']}_{i}"
        )

        docs.append(chunk["text"])

        metadatas.append({
            "source": chunk["source"],
            "page": chunk["page"]
        })

    if ids:
        collection.add(
            ids=ids,
            documents=docs,
            embeddings=embeddings,
            metadatas=metadatas
        )

    print(f"{file} : {len(ids)} passages chargés")

print("\nBase ChromaDB créée avec succès.")
print("Collection :", COLLECTION_NAME)
print("Total passages :", collection.count())
