import os
import json

INPUT_DIR = "output/json"
OUTPUT_DIR = "output/chunks"

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


def chunk_text(
    text,
    chunk_size=200,
    overlap=50
):
    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunks.append(
            text[start:end]
        )

        start += (
            chunk_size - overlap
        )

    return chunks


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

        documents = json.load(f)

    output_chunks = []

    for doc in documents:

        text = doc["text"]

        # ==========================
        # Cas FAQ
        # ==========================

        if "FAQ" in file:

            sections = text.split(
                "------------------------------------------------------------"
            )

            for section in sections:

                section = section.strip()

                if len(section) > 20:

                    output_chunks.append(
                        {
                            "source": doc["source"],
                            "page": doc["page"],
                            "text": section
                        }
                    )

            continue

        # ==========================
        # Cas PE1 / PE2
        # ==========================

        elif "PE1_PE2" in file:

            output_chunks.append(
                {
                    "source": doc["source"],
                    "page": doc["page"],
                    "text": text
                }
            )

            continue

        # ==========================
        # Cas normal
        # ==========================

        page_chunks = chunk_text(
            text
        )

        for chunk in page_chunks:

            output_chunks.append(
                {
                    "source": doc["source"],
                    "page": doc["page"],
                    "text": chunk
                }
            )

    output = {
        "n_chunks": len(output_chunks),
        "chunks": output_chunks
    }

    out_path = os.path.join(
        OUTPUT_DIR,
        file
    )

    with open(
        out_path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            output,
            f,
            ensure_ascii=False,
            indent=2
        )

    print(
        file,
        "->",
        len(output_chunks),
        "chunks"
    )
