import pandas as pd

question = input("Question : ").strip().lower()

files = [
    ("PE1", "documents/Liste PE1.xlsx"),
    ("PE2", "documents/Liste PE2.xlsx"),
    ("SU2", "documents/Liste SU2.xlsx")
]

found = False

for nom, path in files:

    try:

        df = pd.read_excel(
            path,
            header=1
        )

        df = df.fillna("")

        for _, row in df.iterrows():

            texte = " ".join(
                map(str, row.values)
            ).lower()

            if question in texte:

                print("\n================")
                print("RESULTAT")
                print("================\n")

                print(f"Liste : {nom}")

                print(
                    f"Code : {row.iloc[0]}"
                )

                print(
                    f"Libellé : {row.iloc[1]}"
                )

                found = True

    except Exception as e:

        print(
            f"Erreur {nom} : {e}"
        )

if not found:

    print(
        "\nDésolé, aucune correspondance trouvée."
    )
