import chromadb

client = chromadb.PersistentClient(
    path="chroma_db"
)

collection = client.get_collection(
    "urgences"
)

results = collection.query(

    query_texts=[
        "Qui est exonéré du FPU ?"
    ],

    n_results=5
)

print(results["documents"])
