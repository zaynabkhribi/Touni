# Guide touristique de la Tunisie (RAG)

Application de question-réponse en Python qui répond uniquement à partir d'un corpus de 5 PDF sur le tourisme en Tunisie (français et anglais). Une question posée en anglais peut retrouver un passage écrit en français, grâce à un modèle d'embedding multilingue.

## Corpus

Les documents sont dans `data/raw/`. Leurs sources et licences sont listées dans `data/SOURCES.md`.

| Fichier | Langue |
|---|---|
| djerba_en.pdf | anglais |
| sousse_fr.pdf | français |
| tozeur_en.pdf | anglais |
| gastronomie_tunisienne_fr.pdf | français |
| brochure_generale_fr.pdf | français |

La langue est déduite du suffixe du nom de fichier (`_fr` ou `_en`).

## Pipeline et fichiers

| Étape | Fichier | Fonction |
|---|---|---|
| 1. Loading | `src/loader.py` | `load_documents()` |
| 2. Parsing et prétraitement | `src/loader.py`, `src/preprocess.py` | `load_documents()`, `preprocess_pages()`, `clean_text()` |
| 3. Chunking et métadonnées | `src/chunking.py` | `chunk_documents()` |
| 4. Embeddings | `src/embeddings.py` | `embed_passages()`, `embed_query()` |
| 5. Indexation et stockage | `src/vectorstore.py` | `build_index()` |
| 6. Retrieval | `src/retriever.py` | `retrieve()` |
| 7. Augmentation du contexte | `src/prompting.py` | `build_prompt()` |
| 8. Génération avec sources | `src/generator.py`, `src/pipeline.py` | `generate_answer()`, `answer_question()` |

L'interface est dans `app.py` (Streamlit). Les scripts `scripts/ingest.py`, `scripts/calibrate.py` et `scripts/run_tests.py` servent à construire l'index, régler le seuil et lancer les tests.

## Choix techniques

- PyMuPDF pour extraire le texte page par page, ce qui conserve le numéro de page.
- LangChain `RecursiveCharacterTextSplitter`, 700 caractères avec 100 de chevauchement, appliqué page par page pour que chaque chunk ait une page exacte.
- `intfloat/multilingual-e5-small` (384 dimensions, 512 tokens) : multilingue, et sa limite de 512 tokens évite de tronquer les chunks, contrairement à `paraphrase-multilingual-MiniLM-L12-v2` (128 tokens).
- Chroma en mode persistant, index HNSW avec distance cosinus.
- Groq (modèle `openai/gpt-oss-120b`, voir `src/config.py`) pour la génération, sans GPU local.
- Deux garde-fous contre les réponses inventées : un seuil de similarité sur le meilleur chunk, puis une consigne qui demande au LLM de répondre `INSUFFICIENT_INFO` si le contexte ne suffit pas.

## Installation

```bash
git clone <url-du-depot>
cd rag-tunisia-tourism
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

Copiez `.env.example` en `.env` et ajoutez votre clé Groq (gratuite sur console.groq.com) :

```
GROQ_API_KEY=votre_cle
```

Le fichier `.env` est ignoré par Git. Ne le publiez jamais.

## Lancement

```bash
python scripts/ingest.py        # construit l'index (une seule fois, ou après changement du corpus)
streamlit run app.py            # lance l'interface
```

Pour régler le seuil de similarité, puis lancer les tests :

```bash
python scripts/calibrate.py     # lit data/calibration.json
python scripts/run_tests.py     # lit data/tests.json, écrit results.csv
```

Le premier lancement télécharge le modèle d'embedding (environ 470 Mo).

## Fonctionnalités de l'interface

- Saisie d'une question, réponse et sources (fichier et page).
- Mode diagnostic : affiche les chunks récupérés avec leur score.
- Quand le corpus ne permet pas de répondre, Touni affiche un message d'information insuffisante et aucune source (aucune recherche web : il répond uniquement à partir des documents).
- Historique de la session, avec bouton pour l'effacer.
- Curseurs pour le Top-k et le seuil de similarité.

## Limites

Les PDF très mis en page (colonnes, tableaux) peuvent produire du texte désordonné après extraction. Il n'y a pas d'OCR : les documents scannés ne sont pas pris en charge.
