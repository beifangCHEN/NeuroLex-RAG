import os
import chromadb
import requests
import pandas as pd


QUESTIONS_FILE = "test_questions.txt"

RESULTS = []


client = chromadb.PersistentClient(
    path="chroma_db"
)

collection = client.get_collection(
    "urgences"
)


with open(
    QUESTIONS_FILE,
    "r",
    encoding="utf-8"
) as f:

    questions = [
        line.strip()
        for line in f
        if line.strip()
    ]


for question in questions:

    print(
        "\n========================="
    )

    print(
        "QUESTION :",
        question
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

Utilise seulement le contexte.

Si aucune information pertinente
n'est trouvée :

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

    sources = sorted(
        list(
            set(
                meta["source"]
                for meta
                in results["metadatas"][0]
            )
        )
    )

    print("\nREPONSE :\n")

    print(answer)

    print("\nSOURCES :")

    for source in sources:

        print(
            "-",
            source
        )

    RESULTS.append(
        {
            "Question": question,
            "Réponse": answer,
            "Sources": "; ".join(sources)
        }
    )


df = pd.DataFrame(
    RESULTS
)

df.to_excel(
    "resultats_tests.xlsx",
    index=False
)

print(
    "\n\n✅ Rapport enregistré : resultats_tests.xlsx"
)
