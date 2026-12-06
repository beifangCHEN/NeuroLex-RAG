import os
import json
import chromadb

client = chromadb.PersistentClient(
    path="chroma_db"
)

collection = client.get_or_create_collection(
    name="urgences"
)

INPUT_DIR = "output/embeddings"

for file in os.listdir(INPUT_DIR):

    path = os.path.join(
        INPUT_DIR,
        file
    )

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:

        data = json.load(f)

    chunks = data["chunks"]
    embeddings = data["embeddings"]

    ids = []
    docs = []
    metadatas = []

    for i, chunk in enumerate(chunks):

        ids.append(
            f"{chunk['source']}_{chunk['page']}_{i}"
        )

        docs.append(
            chunk["text"]
        )

        metadatas.append(
            {
                "source": chunk["source"],
                "page": chunk["page"]
            }
        )

    collection.add(
        ids=ids,
        documents=docs,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(
        file,
        "chargé"
    )

print(
    "\nBase Chroma créée."
)
