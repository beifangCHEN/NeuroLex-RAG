# NeuroLex RAG

## Sujet

Facturation des forfaits supplémentaires des services d'urgence en France.

---

# Contexte

Dans le cadre de mon alternance à l'hôpital, j'ai participé à des activités liées à la vérification des patients pouvant donner lieu à la facturation de forfaits ou de suppléments.

J'ai découvert que ces suppléments ne sont pas facturés au hasard. Ils reposent sur :

- des textes réglementaires ;
- des arrêtés ;
- des guides techniques ;
- des listes CIM-10 officielles ;
- des référentiels de facturation hospitalière.

Je me suis alors demandé s'il était possible de développer un projet NeuroLex RAG capable de répondre à des problématiques réelles de facturation hospitalière.

L'objectif est de construire un système RAG capable de répondre à des questions relatives à la facturation des urgences hospitalières françaises à partir d'un corpus documentaire réglementaire tout en affichant les sources utilisées.

---

# Objectifs

Créer un assistant capable de :

- rechercher une information dans un corpus documentaire ;
- retrouver les documents réglementaires pertinents ;
- répondre à des questions concernant la facturation des urgences ;
- afficher les sources utilisées ;
- visualiser certaines statistiques du corpus.

---

# Corpus documentaire

Le corpus contient environ 24 documents.

## Sources principales

- Legifrance
- Ameli
- Santé.gouv.fr
- Documentation ATIH
- Documentation FIDES Urgences
- Réforme du financement des urgences
- Listes PE1
- Listes PE2
- Liste SU2

## Types de documents

| Format | Nombre |
|----------|----------|
| HTML | 8 |
| PDF | 7 |
| DOCX | 2 |
| TXT | 4 |
| XLSX | 1 |
| CSV | 1 |
| TSV | 1 |

L'utilisation de plusieurs formats permet de vérifier que le système fonctionne correctement avec différentes sources documentaires.

---

# Architecture du système

Documents -> Parsing -> Chunking -> Embeddings -> ChromaDB -> Recherche vectorielle -> Qwen 2.5 (Ollama) -> Réponse + Sources

---

# Technologies utilisées

## Langage

- Python

## Parsing

- BeautifulSoup
- pdfplumber
- python-docx
- pandas

## Embeddings

- sentence-transformers
- paraphrase-multilingual-MiniLM-L12-v2

Dimension des vecteurs :

```text
384 dimensions
```

## Base vectorielle

- ChromaDB

## LLM local

- Ollama
- Qwen2.5:3B

## Interface utilisateur

- Streamlit

---

# Étapes réalisées

## Étape 1 – Constitution du corpus

- Collecte des documents
- Vérification des sources
- Organisation du corpus

## Étape 2 – Parsing

Conversion automatique des formats :

- HTML
- PDF
- DOCX
- TXT
- XLSX
- CSV
- TSV

vers un format JSON unique.

## Étape 3 – Chunking

Paramètres utilisés :

```text
Chunk size : 200 caractères
Overlap : 50 caractères
```

## Étape 4 – Embeddings

Modèle :

```text
paraphrase-multilingual-MiniLM-L12-v2
```

Résultat :

```text
384 dimensions
```

pour chaque passage.

## Étape 5 – RAG

Pipeline :

Question -> Recherche vectorielle -> Passages pertinents -> Qwen 2.5 -> Réponse -> Sources

## Étape 6 – Interface Web

Application Streamlit permettant :

- une présentation du contexte métier ;
- une visualisation des principaux forfaits et suppléments ;
- la saisie d'une question ;
- le choix parmi plusieurs questions de test ;
- l'affichage de la réponse ;
- l'affichage des sources et des extraits utilisés ;
- la consultation des statistiques du corpus.

---

# Installation

## Création de l'environnement

```bash
python3 -m venv venv
source venv/bin/activate
```

## Installation des dépendances

```bash
pip install -r requirements.txt
```

## Démarrer Ollama

```bash
ollama serve
```

## Vérifier les modèles

```bash
ollama list
```

## Lancer l'application

```bash
streamlit run app.py
```

---

# Utilisation

1. Ouvrir l'application Streamlit.
2. Saisir une question dans le champ de recherche.
3. Cliquer sur « Envoyer ».
4. Consulter la réponse générée.
5. Vérifier les sources affichées sous la réponse.

---

# Évaluation

| Question | Résultat | Pourquoi ? |
|-----------|-----------|-----------|
| Le forfait patient urgences est-il pris en charge par l'Assurance Maladie ? | ✅ | Le système retrouve un passage indiquant que le FPU reste à la charge du patient ou de sa complémentaire santé et produit une réponse cohérente. |
| À quoi sert la réforme du financement des urgences ? | ✅ | Plusieurs documents sur la réforme sont retrouvés et le système explique correctement l'objectif général de réorganisation du financement et de la facturation. |
| Qu'est-ce qu'un forfait âge urgences (FU) ? | ✅ | Le système retrouve un passage précisant que plusieurs forfaits existent selon l'âge du patient et qu'ils sont pris en charge à 100 %. |
| Qu'est-ce que le Forfait Patient Urgences (FPU) ? | ⚠️ | Le système retrouve des documents pertinents mais la définition produite reste partiellement inexacte. |
| Quels suppléments peuvent être facturés après un passage aux urgences ? | ⚠️ | La thématique est correctement identifiée mais la liste des suppléments reste incomplète. |
| Peut-on facturer plusieurs suppléments pour un même passage aux urgences ? | ⚠️ | Le système comprend le sujet et répond positivement, mais la justification réglementaire reste insuffisante. |
| Quelle est la différence entre le forfait patient urgences (FPU) et le forfait âge urgences (FU) ? | ⚠️ | Les deux notions sont distinguées mais certaines explications restent imprécises. |
| Qui est exonéré du FPU ? | ⚠️ | Le sujet est identifié mais les documents décrivant les exonérations ne sont pas retrouvés correctement. |
| Comment est calculé le coût d'un passage aux urgences ? | ⚠️ | Le système identifie le thème de la facturation mais ne retrouve pas les passages décrivant précisément le calcul du coût. |
| Que se passe-t-il si un patient est hospitalisé après son passage aux urgences ? | ⚠️ | Le système identifie correctement le thème de la question mais ne retrouve pas les passages expliquant précisément les conséquences de l'hospitalisation sur la facturation. |

---

# Résultats

Le système est capable :

- d'interroger un corpus documentaire local ;
- de retrouver des passages documentaires ;
- de générer une réponse à partir du contexte retrouvé ;
- d'afficher les sources utilisées ;
- de fonctionner entièrement en local.

Le prototype est aujourd'hui fonctionnel de bout en bout.

---

# Analyse critique
- Les mots-clés les plus fréquents reflètent une forte présence de diagnostics CIM‑10 dans le corpus. Des termes tels que « intoxication », « fracture », « lésion » ou « traumatique » apparaissent fréquemment car les listes réglementaires représentent une part importante des documents indexés.

- La taille moyenne des passages est de 196 caractères, ce qui est très proche de la taille cible définie lors du chunking (200 caractères).
La majorité des passages possède donc une taille homogène, ce qui facilite l'indexation vectorielle et la recherche sémantique. Quelques passages atypiques restent présents, avec une taille maximale de 2092 caractères, ce qui constitue une piste d'amélioration future.

Les tests montrent que les limitations du système ne proviennent pas principalement du modèle de langage.

Le principal problème est la qualité du retrieval.

Dans plusieurs cas, des documents pertinents existent dans le corpus mais les passages réellement utiles ne sont pas sélectionnés lors de la recherche vectorielle.

Cette expérience m'a permis de comprendre qu'un système RAG dépend autant de la qualité du moteur de recherche documentaire que du modèle de langage utilisé.

---

# Limites

Les principales limites observées concernent :

- la qualité du retrieval ;
- certaines questions relatives aux listes réglementaires PE1 et PE2 ;
- les questions nécessitant une recherche exacte sur les codes CIM-10 ;
- les réponses liées à certains montants ou cas particuliers ;
- les questions très spécifiques liées aux actes CCAM.

---

# Pistes d'amélioration

- amélioration du retrieval ;
- comparaison de plusieurs modèles d'embedding ;
- découpage par paragraphes ou par titres ;
- reranking des passages ;
- moteur spécifique pour les listes PE1, PE2 et SU2 ;
- recherche dédiée aux codes CIM-10 ;
- historique des conversations ;
- dashboard analytique plus complet.

---


# Bilan

Le prototype NeuroLex RAG est aujourd'hui fonctionnel de bout en bout :

- constitution du corpus ;
- parsing multi-formats ;
- génération des embeddings ;
- indexation dans ChromaDB ;
- génération des réponses avec Qwen 2.5 ;
- interface Streamlit ;
- affichage des sources ;
- évaluation sur des questions métiers.

Les résultats obtenus montrent que les principales améliorations futures concernent la qualité de la recherche documentaire et l'exploitation des listes réglementaires spécialisées.

---

# Auteur

CHEN Beifang

Master 1 IID

Projet NeuroLex RAG

Année universitaire 2026-2027