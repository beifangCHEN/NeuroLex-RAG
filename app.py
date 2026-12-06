import streamlit as st
import pandas as pd
import os
import json
import matplotlib.pyplot as plt
from collections import Counter

from scripts.rag_engine import ask_rag


# ==================================================
# CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="NeuroLex RAG",
    page_icon="🏥",
    layout="wide"
)

DOCUMENTS_DIR = "documents"
CHUNKS_DIR = "output/chunks"


# ==================================================
# HEADER
# ==================================================

st.title("🏥 NeuroLex RAG")

st.write(
    "Facturation des forfaits supplémentaires "
    "des services d'urgence en France"
)


# ==================================================
# PRESENTATION
# ==================================================

with st.expander("📖 Présentation"):

    image_path = "images/forfaits_supplementaires.png"

    if os.path.exists(image_path):

        st.image(
            image_path,
            width="stretch",
            caption="Principaux forfaits et suppléments de facturation aux urgences"
        )

    st.markdown("""
### Organisation de la facturation des urgences

Cette figure présente les principaux éléments entrant dans la
facturation d’un passage aux urgences.

Le coût final peut être constitué de plusieurs forfaits et suppléments :

- Supplément ambulance (SUM)
- Forfait Patient Urgences (FPU)
- Forfait Âge Urgences (FU0 à FU4)
- Supplément de gravité (SU2, SU3)
- Supplément pédiatrique (PE1, PE2)
- Supplément imagerie (SIM, SIC)
- Supplément biologie (SUB, SB2, SB3)
- Supplément Avis Spécialiste (SAS)
- Suppléments de Permanence des Soins (SUN, SUF, SSN, SSF)

Ces forfaits et suppléments constituent le cœur du corpus documentaire
utilisé dans le projet NeuroLex RAG.
""")


# ==================================================
# ONGLETS
# ==================================================

tab1, tab2 = st.tabs(
    [
        "💬 Discussion RAG",
        "📊 Analyse du corpus"
    ]
)


# ==================================================
# ONGLET 1 : DISCUSSION RAG
# ==================================================

with tab1:

    st.header("💬 Discussion avec NeuroLex RAG")

    questions = [

        "Qu'est-ce que le Forfait Patient Urgences (FPU) ?",

        "Quels suppléments peuvent être facturés après un passage aux urgences ?",

        "Comment est calculé le coût d'un passage aux urgences ?",

        "Quand un supplément SAS est-il facturé ?",

        "Qui est exonéré du FPU ?",

        "L'acte GAJA002 ouvre-t-il droit au supplément SU2 ?",

        "Le choléra sans précision (A00.9) permet-il la facturation du supplément PE2 ?",

        "Le forfait patient urgences est-il pris en charge par l'Assurance Maladie ?",

        "Qui est exonéré du paiement du FPU ?",

        "Quelle différence existe entre PE1 et PE2 ?"

    ]

    question = st.selectbox(
        "Choisir une question",
        questions
    )

    question_libre = st.text_input(
        "Ou saisir votre propre question"
    )

    if question_libre.strip():

        question = question_libre.strip()

    if st.button("Envoyer", type="primary"):

        try:

            with st.spinner(
                "Recherche documentaire en cours..."
            ):

                answer, sources = ask_rag(question)

            st.subheader("📖 Réponse")

            st.write(answer)

            st.subheader("📚 Sources")

            if sources:

                for i, source in enumerate(
                    sources,
                    start=1
                ):

                    with st.expander(
                        f"[{i}] {source.get('source', 'Document inconnu')} "
                        f"• page {source.get('page', 'N/A')}"
                    ):

                        st.markdown(
                            f"""
**Fichier :** {source.get('source', 'Inconnu')}

**Page :** {source.get('page', 'N/A')}

**Extrait cité :**
"""
                        )

                        st.info(
                            source.get(
                                "text",
                                "Aucun extrait disponible."
                            )
                        )

            else:

                st.warning(
                    "Aucune source documentaire trouvée."
                )

        except Exception as e:

            st.error(
                f"Une erreur est survenue : {e}"
            )


# ==================================================
# ONGLET 2 : ANALYSE DU CORPUS
# ==================================================

with tab2:

    st.header("📊 Analyse du corpus documentaire")


    # ==================================================
    # 1. DOCUMENTS PAR FORMAT
    # ==================================================

    st.subheader("📂 Documents par format")

    formats = []

    if os.path.exists(DOCUMENTS_DIR):

        for f in os.listdir(DOCUMENTS_DIR):

            path = os.path.join(
                DOCUMENTS_DIR,
                f
            )

            if os.path.isfile(path):

                extension = os.path.splitext(f)[1]

                if extension:

                    formats.append(
                        extension.replace(".", "").upper()
                    )

        formats_df = pd.DataFrame(
            Counter(formats).items(),
            columns=[
                "Format",
                "Nombre"
            ]
        )

        if not formats_df.empty:

            col1, col2 = st.columns([1, 1])

            with col1:

                fig, ax = plt.subplots(
                    figsize=(4, 4)
                )

                ax.pie(
                    formats_df["Nombre"],
                    labels=formats_df["Format"],
                    autopct="%1.1f%%",
                    startangle=90
                )

                ax.axis("equal")

                st.pyplot(fig)

                plt.close(fig)

            with col2:

                st.dataframe(
                    formats_df,
                    width="stretch",
                    hide_index=True
                )

        else:

            st.warning(
                "Aucun document trouvé."
            )

    else:

        st.warning(
            "Dossier documents introuvable."
        )


    # ==================================================
    # 2. LECTURE DES CHUNKS
    # ==================================================

    labels = []
    values = []
    sizes = []

    if os.path.exists(CHUNKS_DIR):

        for f in os.listdir(CHUNKS_DIR):

            path = os.path.join(
                CHUNKS_DIR,
                f
            )

            if not os.path.isfile(path):
                continue

            try:

                with open(
                    path,
                    encoding="utf-8"
                ) as fp:

                    data = json.load(fp)

                # Nombre de chunks par document

                if "n_chunks" in data:

                    labels.append(f[:30])

                    values.append(
                        data["n_chunks"]
                    )

                # Taille des passages

                if "chunks" in data:

                    for chunk in data["chunks"]:

                        if isinstance(chunk, str):

                            sizes.append(
                                len(chunk)
                            )

                        elif isinstance(chunk, dict):

                            sizes.append(
                                len(
                                    chunk.get("text", "")
                                )
                            )

            except (
                json.JSONDecodeError,
                OSError,
                TypeError
            ) as e:

                st.warning(
                    f"Impossible de lire {f} : {e}"
                )


    # ==================================================
    # 3. NOMBRE DE CHUNKS PAR DOCUMENT
    # ==================================================

    st.subheader("📄 Nombre de chunks par document")

    if values:

        chunks_df = pd.DataFrame(
            {
                "Document": labels,
                "Chunks": values
            }
        )

        chunks_df = chunks_df.sort_values(
            by="Chunks",
            ascending=False
        )

        st.bar_chart(
            chunks_df.set_index("Document")
        )

    else:

        st.warning(
            "Aucune information sur les chunks disponible."
        )


    # ==================================================
    # 4. DISTRIBUTION DE LA TAILLE DES PASSAGES
    # ==================================================

    st.subheader("📏 Distribution de la taille des passages")

    if sizes:

        # Graphique réduit

        fig, ax = plt.subplots(
            figsize=(5, 2.5)
        )

        ax.hist(
            sizes,
            bins=20,
            edgecolor="black"
        )

        ax.set_xlabel(
            "Taille (caractères)"
        )

        ax.set_ylabel(
            "Nombre de passages"
        )

        ax.set_title(
            "Distribution de la taille des chunks",
            fontsize=10
        )

        ax.tick_params(
            labelsize=8
        )

        fig.tight_layout()

        st.pyplot(
            fig,
            use_container_width=False
        )

        plt.close(fig)


        # ==================================================
        # 5. STATISTIQUES DE LA TAILLE DES PASSAGES
        # ==================================================

        st.subheader("📊 Statistiques des passages")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Taille moyenne",
            f"{sum(sizes) / len(sizes):.0f} caractères"
        )

        col2.metric(
            "Taille minimale",
            f"{min(sizes)} caractères"
        )

        col3.metric(
            "Taille maximale",
            f"{max(sizes)} caractères"
        )


        # ==================================================
        # 6. CHUNKS DE MOINS DE 50 CARACTÈRES
        # ==================================================

        short_chunks = sum(
            1 for size in sizes if size < 50
        )

        percentage_short = (
            short_chunks / len(sizes) * 100
        )

        st.metric(
            "Chunks de moins de 50 caractères",
            f"{short_chunks} ({percentage_short:.1f} %)"
        )

    else:

        st.warning(
            "Aucune donnée sur la taille des passages disponible."
        )


    # ==================================================
    # 7. STATISTIQUES GENERALES
    # ==================================================

    documents_count = len(formats)

    chunks_count = sum(values)

    st.subheader("📈 Statistiques générales")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Documents",
        documents_count
    )

    col2.metric(
        "Chunks",
        chunks_count
    )

    col3.metric(
        "Embedding",
        "384 dimensions"
    )


    # ==================================================
    # 8. VALIDATION EXPERIMENTALE
    # ==================================================

    st.subheader("✅ Questions de validation")

    validation = pd.DataFrame({

        "Question": [

            "Qu'est-ce que le FPU ?",

            "Quels suppléments peuvent être facturés ?",

            "Comment est calculé le coût ?",

            "Quand SAS est-il facturé ?",

            "Qui est exonéré du FPU ?",

            "GAJA002 ouvre-t-il droit au SU2 ?",

            "A00.9 permet-il PE2 ?",

            "Le FPU est-il pris en charge ?",

            "Qui est exonéré du paiement du FPU ?",

            "Différence PE1 / PE2 ?"

        ],

        "Résultat": [

            "✅",

            "✅",

            "✅",

            "⚠️",

            "⚠️",

            "❌",

            "❌",

            "✅",

            "⚠️",

            "❌"

        ]

    })

    st.dataframe(
        validation,
        use_container_width=True,
        hide_index=True
    )


    # ==================================================
    # 9. LIMITES
    # ==================================================

    st.subheader("⚠️ Limites")

    st.markdown("""
- Certaines réponses restent imprécises.
- Les questions relatives aux suppléments PE1 et PE2 restent difficiles.
- Le mécanisme de recherche documentaire (retrieval) constitue un axe d'amélioration.
- Les listes réglementaires sont difficiles à exploiter avec un système RAG classique.
- La qualité des réponses dépend de la pertinence des documents récupérés.
""")


    # ==================================================
    # 10. CONCLUSION
    # ==================================================

    st.subheader("🎯 Conclusion")

    st.markdown("""
Le prototype NeuroLex RAG intègre les principales étapes d'un système
de recherche augmentée par génération (RAG) :

- ✅ Constitution du corpus documentaire
- ✅ Parsing de documents multi-formats
- ✅ Découpage des documents en chunks
- ✅ Génération des embeddings
- ✅ Stockage vectoriel avec ChromaDB
- ✅ Génération des réponses avec Ollama et Qwen 2.5
- ✅ Interface interactive avec Streamlit
- ✅ Validation expérimentale

**Le prototype est fonctionnel de bout en bout.**
""")


# ==================================================
# FOOTER
# ==================================================

st.markdown("---")

st.caption(
    "Projet NeuroLex RAG • M1 IID • CHEN Beifang"
)