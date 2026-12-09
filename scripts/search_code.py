import pandas as pd

question = input(
    "Question : "
).strip().lower()

files = [
    ("PE1", "documents/XLSX_Liste PE1.xlsx"),
    ("PE2", "documents/TSV_Liste PE2.tsv"),
    ("SU2", "documents/CSV_Liste SU2.csv")
]

found = False

for nom, path in files:

    try:

        if path.endswith(".xlsx"):

            df = pd.read_excel(
                path,
                header=1
            )

        elif path.endswith(".tsv"):

            df = pd.read_csv(
                path,
                sep="\t"
            )

        elif path.endswith(".csv"):

            df = pd.read_csv(
                path
            )

        else:

            continue

        df = df.fillna("")

        for _, row in df.iterrows():

            texte = " ".join(
                map(str, row.values)
            ).lower()

            if question in texte:

                print("\n================")
                print("RESULTAT")
                print("================\n")

                print(
                    f"Liste : {nom}"
                )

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