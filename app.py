import inspect
import json
import os
import re
import uuid
from collections import Counter
from datetime import datetime

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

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
IMAGE_PATH = "images/forfaits_supplementaires.png"


# ==================================================
# INITIALISATION DES CONVERSATIONS
# ==================================================

if "conversations" not in st.session_state:
    st.session_state.conversations = []

if "active_conversation_id" not in st.session_state:
    first_id = str(uuid.uuid4())
    st.session_state.conversations.append({
        "id": first_id,
        "title": "Nouvelle conversation",
        "created_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "messages": []
    })
    st.session_state.active_conversation_id = first_id

# Migration simple de l'ancienne version, si elle existe dans la session.
if "history" in st.session_state and st.session_state.history:
    if not any(conv.get("messages") for conv in st.session_state.conversations):
        migrated_id = st.session_state.active_conversation_id
        active = next(
            conv for conv in st.session_state.conversations
            if conv["id"] == migrated_id
        )
        active["messages"] = st.session_state.history
        if active["messages"]:
            active["title"] = active["messages"][0].get(
                "question", "Conversation"
            )[:45]
    del st.session_state["history"]


def get_active_conversation():
    """Retourne la conversation actuellement sélectionnée."""
    for conversation in st.session_state.conversations:
        if conversation["id"] == st.session_state.active_conversation_id:
            return conversation

    # Sécurité : recréer une conversation si l'identifiant actif est introuvable.
    new_conversation = {
        "id": str(uuid.uuid4()),
        "title": "Nouvelle conversation",
        "created_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "messages": []
    }
    st.session_state.conversations.append(new_conversation)
    st.session_state.active_conversation_id = new_conversation["id"]
    return new_conversation


# ==================================================
# FONCTIONS UTILITAIRES
# ==================================================

def call_ask_rag(question, k):
    """Appelle ask_rag avec K si la fonction accepte k ou top_k."""
    try:
        parameters = inspect.signature(ask_rag).parameters
    except (TypeError, ValueError):
        return ask_rag(question)

    if "k" in parameters:
        return ask_rag(question, k=k)
    if "top_k" in parameters:
        return ask_rag(question, top_k=k)
    return ask_rag(question)


def load_corpus_data():
    """Charge les formats des documents et les textes des chunks JSON."""
    formats = []
    sizes = []
    all_text_parts = []
    read_errors = []

    if os.path.isdir(DOCUMENTS_DIR):
        for filename in os.listdir(DOCUMENTS_DIR):
            filepath = os.path.join(DOCUMENTS_DIR, filename)
            if os.path.isfile(filepath):
                extension = os.path.splitext(filename)[1].upper().lstrip(".")
                if extension:
                    formats.append(extension)

    if os.path.isdir(CHUNKS_DIR):
        for filename in os.listdir(CHUNKS_DIR):
            filepath = os.path.join(CHUNKS_DIR, filename)
            if not os.path.isfile(filepath) or not filename.lower().endswith(".json"):
                continue

            try:
                with open(filepath, "r", encoding="utf-8") as file:
                    data = json.load(file)

                if not isinstance(data, dict):
                    read_errors.append(f"{filename} : la structure JSON doit être un objet.")
                    continue

                chunks = data.get("chunks", [])
                if not isinstance(chunks, list):
                    read_errors.append(f"{filename} : la clé 'chunks' doit contenir une liste.")
                    continue

                for chunk in chunks:
                    if isinstance(chunk, str):
                        chunk_text = chunk
                    elif isinstance(chunk, dict):
                        chunk_text = chunk.get("text", "")
                    else:
                        continue

                    if isinstance(chunk_text, str):
                        sizes.append(len(chunk_text))
                        all_text_parts.append(chunk_text)

            except (json.JSONDecodeError, OSError, TypeError) as error:
                read_errors.append(f"{filename} : {error}")

    return formats, sizes, " ".join(all_text_parts), read_errors


def display_source(source, index):
    """Affiche une source documentaire retournée par le moteur RAG."""

    if isinstance(source, dict):

        source_name = source.get(
            "source",
            source.get(
                "file",
                "Document inconnu"
            )
        )

        page = source.get(
            "page",
            "N/A"
        )

        source_text = source.get(
            "text",
            source.get(
                "content",
                "Aucun extrait disponible."
            )
        )

    else:

        source_name = f"Source {index}"
        page = "N/A"
        source_text = str(source)

    with st.expander(
        f"[{index}] {source_name} • page {page}"
    ):

        st.markdown(
            "**Extrait cité :**"
        )

        st.info(
            source_text
        )
        
# ==================================================
# EN-TÊTE
# ==================================================

st.title("🏥 NeuroLex RAG")
st.write(
    "Facturation des forfaits supplémentaires "
    "des services d'urgence en France"
)


# ==================================================
# PRÉSENTATION
# ==================================================

with st.expander("📖 Présentation"):
    if os.path.exists(IMAGE_PATH):
        st.image(
            IMAGE_PATH,
            use_container_width=True,
            caption=(
                "Principaux forfaits et suppléments "
                "de facturation aux urgences"
            )
        )
    else:
        st.warning(f"Image introuvable : {IMAGE_PATH}")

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
# BARRE LATÉRALE : HISTORIQUE DES CONVERSATIONS
# ==================================================

with st.sidebar:
    st.subheader("💬 Conversations")

    if st.button("➕ Nouvelle conversation", use_container_width=True):
        new_conversation = {
            "id": str(uuid.uuid4()),
            "title": "Nouvelle conversation",
            "created_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "messages": []
        }
        st.session_state.conversations.append(new_conversation)
        st.session_state.active_conversation_id = new_conversation["id"]
        st.rerun()

    st.markdown("---")
    st.subheader("Historique des conversations")

    if st.session_state.conversations:
        # Les conversations les plus récentes sont affichées en premier.
        for conversation in reversed(st.session_state.conversations):
            conversation_id = conversation["id"]
            title = conversation.get("title", "Nouvelle conversation")
            created_at = conversation.get("created_at", "")
            is_active = conversation_id == st.session_state.active_conversation_id
            button_label = f"{'▶ ' if is_active else ''}{title[:38]}"

            if st.button(
                button_label,
                key=f"select_{conversation_id}",
                use_container_width=True,
                help=f"Conversation créée le {created_at}"
            ):
                st.session_state.active_conversation_id = conversation_id
                st.rerun()

            st.caption(f"🕒 {created_at} · {len(conversation.get('messages', []))} échange(s)")
    else:
        st.caption("Aucune conversation pour le moment.")


# ==================================================
# ONGLETS
# ==================================================

tab1, tab2 = st.tabs([
    "💬 Discussion RAG",
    "📊 Analyse du corpus"
])


# ==================================================
# ONGLET 1 : DISCUSSION RAG
# ==================================================

with tab1:
    conversation = get_active_conversation()
    st.header("💬 Discussion avec NeuroLex RAG")
    st.caption(f"Conversation : {conversation['title']}")

    questions = [
        "Le forfait patient urgences est-il pris en charge par l'Assurance Maladie ?",
        "À quoi sert la réforme du financement des urgences ?",
        "Qu'est-ce qu'un forfait âge urgences (FU) ?",
        "Qu'est-ce que le Forfait Patient Urgences (FPU) ?",
        "Quels suppléments peuvent être facturés après un passage aux urgences ?",
        "Peut-on facturer plusieurs suppléments pour un même passage aux urgences ?",
        "Quelle est la différence entre le forfait patient urgences (FPU) et le forfait âge urgences (FU) ?",
        "Qui est exonéré du FPU ?",
        "Comment est calculé le coût d'un passage aux urgences ?",
        "Que se passe-t-il si un patient est hospitalisé après son passage aux urgences ?",
    ]

    question_selectionnee = st.selectbox(
        "Choisir une question",
        questions,
        key=f"question_select_{conversation['id']}"
    )

    question_libre = st.text_input(
        "Ou saisir votre propre question",
        key=f"question_input_{conversation['id']}"
    )

    question = question_libre.strip() if question_libre.strip() else question_selectionnee

    k = st.slider(
        "Nombre de passages (K)",
        min_value=1,
        max_value=10,
        value=5,
        help=(
            "Ce paramètre est transmis à ask_rag si sa fonction "
            "accepte un argument nommé k ou top_k."
        ),
        key=f"k_slider_{conversation['id']}"
    )

    if st.button("Envoyer", type="primary", key=f"send_{conversation['id']}"):
        try:
            with st.spinner("Recherche documentaire en cours..."):
                result = call_ask_rag(question, k)

            if not isinstance(result, tuple) or len(result) != 2:
                raise ValueError(
                    "ask_rag doit retourner deux éléments : "
                    "(réponse, sources). Vérifiez scripts/rag_engine.py."
                )

            answer, sources = result
            if answer is None:
                answer = "Aucune réponse n'a été générée."
            if sources is None:
                sources = []
            elif not isinstance(sources, (list, tuple)):
                sources = [sources]

            conversation["messages"].append({
                "question": question,
                "answer": answer,
                "sources": list(sources),
                "time": datetime.now().strftime("%d/%m/%Y %H:%M")
            })

            # Le titre de la conversation est créé à partir de sa première question.
            if len(conversation["messages"]) == 1:
                conversation["title"] = question[:45] + ("..." if len(question) > 45 else "")

            st.rerun()

        except Exception as error:
            st.error(f"Une erreur est survenue pendant la recherche : {error}")

    # Affichage des messages de la conversation active uniquement.
    if conversation["messages"]:
        for item in conversation["messages"]:
            with st.chat_message("user"):
                st.write(item["question"])
                st.caption(item.get("time", ""))

            with st.chat_message("assistant"):
                st.write(item["answer"])
                sources = item.get("sources", [])

                if sources:
                    with st.expander(f"📚 Consulter les sources ({len(sources)})"):
                        for index, source in enumerate(sources, start=1):
                            display_source(source, index)
                else:
                    st.caption("Aucune source documentaire retournée.")
    else:
        st.info("Posez votre première question pour commencer cette conversation.")


# ==================================================
# ONGLET 2 : ANALYSE DU CORPUS
# ==================================================

with tab2:
    st.header("📊 Analyse du corpus documentaire")
    formats, sizes, all_text, read_errors = load_corpus_data()

    # --------------------------------------------------
    # 1. DOCUMENTS PAR FORMAT
    # --------------------------------------------------

    st.subheader("📂 Documents par format")
    formats_df = pd.DataFrame(
        Counter(formats).items(),
        columns=["Format", "Nombre"]
    )

    if not formats_df.empty:
        col1, col2 = st.columns([1, 1])
        with col1:
            fig_formats, ax_formats = plt.subplots(figsize=(4, 4))
            ax_formats.pie(
                formats_df["Nombre"],
                labels=formats_df["Format"],
                autopct="%1.1f%%",
                startangle=90
            )
            ax_formats.axis("equal")
            st.pyplot(fig_formats)
            plt.close(fig_formats)

        with col2:
            st.dataframe(
                formats_df,
                use_container_width=True,
                hide_index=True
            )
    else:
        st.warning(f"Aucun document trouvé dans le dossier '{DOCUMENTS_DIR}'.")

    # --------------------------------------------------
    # 2. MOTS-CLÉS
    # --------------------------------------------------

    st.subheader("🔑 Mots-clés")

    stopwords = {
        "dans", "pour", "avec", "sans", "plus", "moins", "cette",
        "sont", "etre", "être", "fait", "page", "patient", "patients",
        "urgences", "forfait", "ainsi", "leur", "leurs", "entre",
        "avoir", "comme", "tout", "tous", "elle", "elles", "nous",
        "vous", "cela", "donc", "mais", "aussi", "lorsque", "peut",
        "doit", "doivent", "selon", "après", "avant"
    }

    words = re.findall(
        r"\b[a-zàâçéèêëîïôûùüÿñæœ]{4,}\b",
        all_text.lower()
    )
    words = [word for word in words if word not in stopwords]
    top_words = Counter(words).most_common(10)

    if top_words:
        words_df = pd.DataFrame(top_words, columns=["Mot", "Occurrences"])
        st.bar_chart(words_df.set_index("Mot"), use_container_width=True)
    else:
        st.info("Aucun texte exploitable pour calculer les mots-clés.")

    # --------------------------------------------------
    # 3. TAILLE DES PASSAGES
    # --------------------------------------------------

    st.subheader("📏 Taille des passages")

    if sizes:
        fig_sizes, ax_sizes = plt.subplots(figsize=(6, 3))
        ax_sizes.hist(sizes, bins=20)
        ax_sizes.set_xlabel("Taille (caractères)")
        ax_sizes.set_ylabel("Nombre de passages")
        ax_sizes.set_title("Distribution de la taille des passages")
        st.pyplot(fig_sizes)
        plt.close(fig_sizes)

        col1, col2, col3 = st.columns(3)
        col1.metric("Taille moyenne", f"{int(sum(sizes) / len(sizes))} caractères")
        col2.metric("Taille minimale", f"{min(sizes)} caractères")
        col3.metric("Taille maximale", f"{max(sizes)} caractères")

        short_chunks = sum(size < 50 for size in sizes)
        short_percentage = 100 * short_chunks / len(sizes)
        st.metric(
            "Passages de moins de 50 caractères",
            f"{short_chunks} ({short_percentage:.1f} %)"
        )
    else:
        st.info("Aucune taille de passage disponible pour l'analyse.")



# ==================================================
# FOOTER
# ==================================================

st.markdown("---")
st.caption("Projet NeuroLex RAG • M1 IID • CHEN Beifang")
