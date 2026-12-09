# NeuroLex RAG : Facturation des forfaits supplémentaires des services d'urgence en France

## Présentation

NeuroLex RAG est un assistant documentaire local consacré à la facturation des forfaits et suppléments des services d'urgence en France.

Le corpus rassemble environ **24 documents** issus notamment de Légifrance, de l'Assurance Maladie, du ministère de la Santé et de la documentation ATIH et FIDES Urgences.

Il permet de rechercher des informations réglementaires, de répondre à des questions métier et d'afficher les documents et extraits utilisés pour construire chaque réponse.

**Formats du corpus :**

| Format | Nombre |
|---|---:|
| HTML | 8 |
| PDF | 7 |
| DOCX | 2 |
| TXT | 4 |
| XLSX | 1 |
| CSV | 1 |
| TSV | 1 |
| **Total** | **24** |

## Architecture

### Pipeline RAG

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
Qwen2.5:3B (Ollama)
   ↓
Réponse générée + sources
   ↓
Interface Streamlit
```

### Modèles et outils

| Étape | Outil / modèle | Rôle et justification |
|---|---|---|
| Langage | Python | Développement de l'ensemble du pipeline et de l'application. |
| Parsing | BeautifulSoup, pdfplumber, python-docx, pandas | Extraction du contenu des fichiers HTML, PDF, DOCX, TXT, XLSX, CSV et TSV. |
| Embeddings | sentence-transformers – `paraphrase-multilingual-MiniLM-L12-v2` | Modèle léger, utilisable localement et adapté aux textes en français. Il produit des vecteurs de **384 dimensions**. |
| Base vectorielle | ChromaDB | Stockage local des passages, des vecteurs et des métadonnées. |
| LLM | Ollama – `qwen2.5:3b` | Génération locale des réponses, avec un compromis entre qualité, rapidité et ressources nécessaires. |
| Interface | Streamlit | Création d'une interface web interactive en Python. |

### Paramètres de découpage

- Taille cible d'un passage (*chunk size*) : **200 caractères**.
- Chevauchement (*overlap*) : **50 caractères**.

## Installation

### 1. Cloner le projet et accéder au dossier

```bash
git clone https://github.com/beifangCHEN/NeuroLex-RAG.git
cd NeuroLex-RAG
```

### 2. Créer et activer l'environnement virtuel

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Installer le modèle local

Installer Ollama, puis télécharger le modèle utilisé par le projet :

```bash
ollama pull qwen2.5:3b
```

### 5. Démarrer Ollama

Si le service Ollama n'est pas déjà actif :

```bash
ollama serve
```

Pour vérifier que le modèle est installé :

```bash
ollama list
```

## Utilisation

### 1. Construire ou reconstruire la base documentaire

```bash
python scripts/parser.py
python scripts/chunker.py
python scripts/embeddings.py
python scripts/chroma_loader.py
```

Ces étapes permettent respectivement d'extraire le contenu des documents, de le découper en passages, de générer les embeddings et de charger les données dans ChromaDB.

### 2. Lancer l'application

À la racine du projet, exécuter :

```bash
streamlit run app.py
```

Ouvrir ensuite l'adresse locale indiquée dans le terminal par Streamlit.

### 3. Interroger NeuroLex RAG

1. Choisir une question prédéfinie ou saisir une question.
2. Régler le nombre de passages à récupérer (K).
3. Cliquer sur **Envoyer**.
4. Lire la réponse générée.
5. Vérifier les sources et les extraits documentaires affichés sous la réponse.
6. Consulter l'onglet d'analyse du corpus pour visualiser les statistiques documentaires.

## Évaluation

### Résultats des tests

L'évaluation réalisée sur **10 questions métier** donne les résultats suivants :

| Résultat | Nombre | Proportion |
|---|---:|---:|
| Réponses correctes | 3 | 30 % |
| Réponses partiellement correctes | 7 | 70 % |
| Réponses incorrectes | 0 | 0 % |
| **Total** | **10** | **100 %** |

Ces résultats proviennent de l'exécution du script `run_tests.py`.

Ces résultats montrent que le système retrouve des informations pertinentes et répond correctement à certaines questions générales sur le FPU et les forfaits des urgences. Plusieurs réponses restent toutefois incomplètes ou insuffisamment précises sur les aspects réglementaires.

### Limites connues

Les principales limites observées concernent :

- la qualité de la recherche vectorielle (*retrieval*) ;
- la recherche dans les listes réglementaires PE1, PE2 et SU2 ;
- les questions nécessitant une recherche exacte sur les codes CIM-10 ;
- les montants et certains cas particuliers ;
- les questions spécifiques aux actes CCAM.

Les tests indiquent que des documents pertinents sont parfois présents dans le corpus, mais que les passages les plus utiles ne sont pas toujours sélectionnés par la recherche vectorielle.

### Expérimentation complémentaire

Une expérimentation complémentaire a été menée à l'aide du script `search_code.py`.

L'objectif était d'explorer une recherche exacte dans les listes réglementaires PE1, PE2 et SU2, afin d'améliorer le traitement de certaines questions portant sur les codes CIM-10 et les actes CCAM.

Les premiers résultats étaient encourageants. Toutefois, cette approche s'éloignait du périmètre principal du projet, qui consiste à développer un système RAG documentaire reposant sur la recherche sémantique.

J'ai donc choisi de mettre cette expérimentation en pause afin de me concentrer sur le développement et l'évaluation du système NeuroLex RAG, conformément aux objectifs du projet.

Cette approche constitue néanmoins une piste d'amélioration future, notamment pour les questions nécessitant une recherche exacte dans des listes réglementaires fortement structurées.

### Pistes d'amélioration

- Améliorer la stratégie de recherche documentaire.
- Comparer plusieurs modèles d'embeddings.
- Tester un découpage par paragraphes ou par titres.
- Ajouter un mécanisme de *reranking*.
- Développer une recherche spécifique pour les listes PE1, PE2 et SU2 et les codes CIM-10.

### Sources documentaires

Le corpus s'appuie notamment sur les sources suivantes :

- Légifrance ;
- Assurance Maladie (Ameli) ;
- ministère de la Santé ;
- documentation ATIH ;
- documentation FIDES Urgences ;
- documentation relative à la réforme du financement des urgences ;
- listes PE1, PE2 et SU2.

Les sources et les extraits associés sont également présentés dans l'application lorsqu'ils sont utilisés pour générer une réponse.

---

**Auteur :** CHEN Beifang  
**Formation :** Master 1 IID  
**Projet :** NeuroLex RAG  
**Année universitaire :** 2026–2027