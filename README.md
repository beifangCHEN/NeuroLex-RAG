# NeuroLex RAG

Assistant RAG local spécialisé dans la facturation des forfaits supplémentaires des services d'urgence en France.

---

# Sujet

Facturation des forfaits supplémentaires des services d'urgence en France.

---

# Contexte

Dans le cadre de mon alternance à l'hôpital, j'ai participé à des activités liées à la vérification des patients pouvant donner lieu à la facturation de forfaits ou de suppléments.

J'ai découvert que ces suppléments ne sont pas facturés au hasard. Ils reposent sur :

- des textes réglementaires ;
- des arrêtés ;
- des guides techniques ;
- des listes CIM‑10 officielles ;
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

Le corpus contient environ **24 documents**.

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
|----------|-----------:|
| HTML | 8 |
| PDF | 7 |
| DOCX | 2 |
| TXT | 4 |
| XLSX | 1 |
| CSV | 1 |
| TSV | 1 |

L'utilisation de plusieurs formats permet de vérifier que le système fonctionne correctement avec différentes sources documentaires.

Le corpus est relativement varié. Les formats dominants sont HTML (33,3 %) et PDF (29,2 %), ce qui est logique puisque la majorité des documents réglementaires proviennent de sites institutionnels et de textes officiels. Les autres formats permettent d'intégrer des listes réglementaires et des documents techniques.

---

# Architecture

```text
Documents
   ↓
Parsing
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
Réponse + Sources
```

---

# Technologies utilisées

## Langage

- Python

## Parsing

- BeautifulSoup
- pdfplumber
- python-docx
- pandas

### Pourquoi ?

Ces bibliothèques permettent d'extraire automatiquement le texte de documents HTML, PDF, DOCX, CSV, TSV et XLSX.

---

## Embeddings

- sentence-transformers
- paraphrase-multilingual-MiniLM-L12-v2

### Pourquoi ?

Ce modèle est léger, fonctionne localement et prend en charge le français.

**Dimension des vecteurs : 384**

---

## Base vectorielle

- ChromaDB

### Pourquoi ?

ChromaDB permet de stocker localement les vecteurs, les textes et les métadonnées sans nécessiter de serveur externe.

---

## LLM local

- Ollama
- Qwen2.5:3B

### Pourquoi ?

Qwen 2.5 offre un bon compromis entre qualité de réponse, rapidité et exécution locale.

---

## Interface utilisateur

- Streamlit

### Pourquoi ?

Streamlit permet de développer rapidement une interface web interactive entièrement en Python.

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

```text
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
```

## Étape 6 – Interface Web

Application Streamlit permettant :

- une présentation du contexte métier ;
- une visualisation des principaux forfaits et suppléments ;
- une zone de conversation ;
- une liste de questions prédéfinies ;
- la saisie libre de questions ;
- le choix du nombre de passages (K) ;
- l'affichage des réponses ;
- l'affichage des sources et des extraits cités ;
- une analyse du corpus documentaire.

## Étape 7 – Datavisualisation

Affichage de :

- la répartition des documents par format ;
- la taille des passages indexés ;
- le nombre de passages par document ;
- les statistiques globales du corpus.

---

# Installation

## Création de l'environnement

```bash
python3 -m venv venv
source venv/bin/activate
```

## Installation des dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Installation du modèle local

```bash
ollama pull qwen2.5:3b
```

## Démarrer Ollama

```bash
ollama serve
```

## Vérifier les modèles installés

```bash
ollama list
```

## Reconstruction de la base vectorielle

Si la base ChromaDB n'est pas présente :

```bash
python scripts/parser.py
python scripts/chunker.py
python scripts/embeddings.py
python scripts/chroma_loader.py
```

## Lancer l'application

```bash
streamlit run app.py
```

---

# Utilisation

1. Ouvrir l'application Streamlit.
2. Choisir une question prédéfinie ou saisir une question libre.
3. Régler le nombre de passages utilisés (K).
4. Cliquer sur « Envoyer ».
5. Consulter la réponse générée.
6. Vérifier les sources affichées sous la réponse.

---

# Évaluation

## Résumé des résultats

- ✅ Réponses correctes : 3
- ⚠️ Réponses partiellement correctes : 7
- ❌ Réponses incorrectes : 0

Les résultats montrent que le système répond correctement aux questions générales liées au FPU et aux forfaits des urgences.

Les principales difficultés concernent l'identification des passages réglementaires les plus pertinents lorsque plusieurs documents traitent d'un même sujet.

| Question | Résultat | Pourquoi ? |
|-----------|-----------|-----------|
| Le forfait patient urgences est-il pris en charge par l'Assurance Maladie ? | ✅ | Le système retrouve un passage indiquant que le FPU reste à la charge du patient ou de sa complémentaire santé et produit une réponse cohérente. |
| À quoi sert la réforme du financement des urgences ? | ✅ | Plusieurs documents sur la réforme sont retrouvés et le système explique correctement l'objectif général de réorganisation du financement et de la facturation. |
| Qu'est-ce qu'un forfait âge urgences (FU) ? | ✅ | Le système retrouve un passage précisant que plusieurs forfaits existent selon l'âge du patient et qu'ils sont pris en charge à 100 %. |
| Qu'est-ce que le Forfait Patient Urgences (FPU) ? | ⚠️ | Le système retrouve des documents pertinents mais la définition produite reste partiellement inexacte. |
| Quels suppléments peuvent être facturés après un passage aux urgences ? | ⚠️ | La thématique est correctement identifiée mais la liste des suppléments reste incomplète. |
| Peut-on facturer plusieurs suppléments pour un même passage aux urgences ? | ⚠️ | Le système comprend le sujet mais la justification réglementaire reste insuffisante. |
| Quelle est la différence entre le forfait patient urgences (FPU) et le forfait âge urgences (FU) ? | ⚠️ | Les deux notions sont distinguées mais certaines explications restent imprécises. |
| Qui est exonéré du FPU ? | ⚠️ | Le sujet est identifié mais les documents décrivant les exonérations ne sont pas retrouvés correctement. |
| Comment est calculé le coût d'un passage aux urgences ? | ⚠️ | Le système identifie la thématique mais ne retrouve pas les passages les plus pertinents. |
| Que se passe-t-il si un patient est hospitalisé après son passage aux urgences ? | ⚠️ | Le système retrouve des documents proches du sujet mais ne répond pas précisément à la question. |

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

Les mots-clés les plus fréquents reflètent une forte présence de diagnostics CIM‑10 dans le corpus. Des termes tels que :

- intoxication ;
- fracture ;
- lésion ;
- traumatique ;

apparaissent fréquemment car les listes réglementaires représentent une part importante des documents indexés.

La taille moyenne des passages est de **196 caractères**, ce qui est très proche de la taille cible définie lors du chunking (200 caractères).

La majorité des passages possède donc une taille homogène, ce qui facilite l'indexation vectorielle et la recherche sémantique.

Quelques passages atypiques restent présents, avec une taille maximale de 2092 caractères, ce qui constitue une piste d'amélioration future.

Les tests montrent que les limitations du système ne proviennent pas principalement du modèle de langage.

Le principal problème identifié est la qualité du retrieval.

Dans plusieurs cas, des documents pertinents existent dans le corpus mais les passages réellement utiles ne sont pas sélectionnés lors de la recherche vectorielle.

Cette expérience m'a permis de comprendre qu'un système RAG dépend autant de la qualité du moteur de recherche documentaire que du modèle de langage utilisé.

---

# Limites

Les principales limites observées concernent :

- la qualité du retrieval ;
- certaines questions relatives aux listes réglementaires PE1 et PE2 ;
- les questions nécessitant une recherche exacte sur les codes CIM‑10 ;
- les réponses liées à certains montants ou cas particuliers ;
- les questions très spécifiques liées aux actes CCAM.

---

# Pistes d'amélioration

- amélioration du retrieval ;
- comparaison de plusieurs modèles d'embedding ;
- découpage par paragraphes ou par titres ;
- reranking des passages ;
- moteur spécifique pour les listes PE1, PE2 et SU2 ;
- recherche dédiée aux codes CIM‑10 ;
- historique des conversations ;
- tableau de bord analytique plus complet.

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

Ce projet m'a permis de comprendre qu'un système RAG dépend autant de la qualité de la recherche documentaire que du modèle de langage utilisé.

---

# Auteur

**CHEN Beifang**

Master 1 IID

Projet NeuroLex RAG

Année universitaire 2026-2027