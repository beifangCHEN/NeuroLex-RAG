import re
import subprocess

question = input("Question hybrid : ")

question_lower = question.lower()

# ============================
# Détection question PE1 PE2
# ============================

cim10_pattern = r"[a-z]\d{2}"

keywords = [
    "pe1",
    "pe2",
    "su2",
    "diagnostic",
    "cim",
    "code",
    "ascaridiase",
    "choléra"
]

if (
    any(word in question_lower for word in keywords)
    or re.search(cim10_pattern, question_lower)
):

    print("\n=== MODE REGLEMENTAIRE ===\n")

    subprocess.run(
        [
            "python",
            "scripts/search_code.py"
        ]
    )

else:

    print("\n=== MODE RAG ===\n")

    subprocess.run(
        [
            "python",
            "scripts/rag.py"
        ]
    )
