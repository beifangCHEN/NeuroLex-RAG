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

Le projet NeuroLex RAG est né de cette problématique réelle.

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

Documents

↓

Parsing

↓

JSON

↓

Chunking

↓

Embeddings

↓

ChromaDB

↓

Recherche vectorielle

↓

Qwen 2.5 (Ollama)

↓

Réponse

↓

Sources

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

Question

↓

Recherche vectorielle

↓

Passages pertinents

↓

Qwen 2.5

↓

Réponse

↓

Sources

## Étape 6 – Interface Web

Application Streamlit permettant :

- poser une question ;
- afficher une réponse ;
- afficher les sources ;
- consulter les statistiques du corpus ;
- visualiser les résultats des tests.

---

# Questions de validation

1. Qu'est-ce que le Forfait Patient Urgences (FPU) ?
2. Quels suppléments peuvent être facturés après un passage aux urgences ?
3. Comment est calculé le coût d'un passage aux urgences ?
4. Quand un supplément SAS est-il facturé ?
5. Qui est exonéré du FPU ?
6. L'acte GAJA002 ouvre-t-il droit au supplément SU2 ?
7. Le choléra sans précision (A00.9) permet-il la facturation du supplément PE2 ?
8. Le forfait patient urgences est-il pris en charge par l'Assurance Maladie ?
9. Qui est exonéré du paiement du FPU ?
10. Quelle différence existe entre PE1 et PE2 ?

---

# Évaluation

| Question | Résultat | Pourquoi ? |
|-----------|-----------|-----------|
| Qu'est-ce que le Forfait Patient Urgences (FPU) ? | ✅ | Le système retrouve plusieurs documents pertinents et fournit une définition cohérente du FPU. |
| Quels suppléments peuvent être facturés après un passage aux urgences ? | ✅ | Le système identifie correctement la thématique des suppléments, même si la liste n'est pas totalement exhaustive. |
| Comment est calculé le coût d'un passage aux urgences ? | ⚠️ | La réponse est globalement cohérente mais reste trop générale et manque de précision réglementaire. |
| Quand un supplément SAS est-il facturé ? | ⚠️ | Le système retrouve le terme SAS mais la définition produite n'est pas totalement exacte. |
| Qui est exonéré du FPU ? | ⚠️ | Le sujet est identifié mais les documents décrivant les exonérations ne sont pas correctement exploités. |
| L'acte GAJA002 ouvre-t-il droit au supplément SU2 ? | ❌ | Question très spécifique liée à un acte CCAM. Le système ne retrouve pas l'information attendue. |
| Le choléra sans précision (A00.9) permet-il la facturation du supplément PE2 ? | ❌ | Les listes PE1/PE2 sont présentes dans le corpus mais ne sont pas correctement exploitées par la recherche sémantique. |
| Le forfait patient urgences est-il pris en charge par l'Assurance Maladie ? | ✅ | La réponse est globalement correcte concernant la prise en charge du FPU. |
| Qui est exonéré du paiement du FPU ? | ⚠️ | Le système comprend la thématique du FPU mais la réponse reste incomplète. |
| Quelle différence existe entre PE1 et PE2 ? | ❌ | Les documents PE1/PE2 sont indexés mais les passages pertinents ne sont pas retrouvés. |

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

# Auteur

CHEN Beifang

Master 1 IID

Projet NeuroLex RAG

Année universitaire 2026-2027