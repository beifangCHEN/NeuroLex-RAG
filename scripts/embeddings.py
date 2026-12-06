import os
import json

from sentence_transformers import SentenceTransformer

INPUT_DIR = "output/chunks"
OUTPUT_DIR = "output/embeddings"

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)

print("Chargement du modèle...")

model = SentenceTransformer(
    "paraphrase-multilingual-MiniLM-L12-v2"
)

print("Modèle chargé.")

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

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    embeddings = model.encode(
        texts,
        show_progress_bar=True
    )

    result = {
        "n_chunks": len(chunks),
        "chunks": chunks,
        "embeddings": embeddings.tolist()
    }

    output_file = os.path.join(
        OUTPUT_DIR,
        file
    )

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            result,
            f,
            ensure_ascii=False,
            indent=2
        )

    print(
        "OK :",
        file
    )

print(
    "\nEmbeddings terminés."
)
