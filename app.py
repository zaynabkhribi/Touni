"""Touni: Streamlit interface for the Tunisia tourism RAG assistant."""
import streamlit as st

from src import config
from src.pipeline import answer_question
from src.theme import apply_theme, format_answer, hero_html, sources_html, web_notice_html
from src.vectorstore import get_collection, index_exists

st.set_page_config(page_title="Touni, guide de la Tunisie", layout="centered", initial_sidebar_state="auto")
apply_theme()

SUGGESTIONS = [
    "Que voir à Sousse ?",
    "What are the famous dishes in Tunisia?",
    "Que faire à Djerba ?",
    "What can I see in Tozeur?",
]

if "history" not in st.session_state:
    st.session_state.history = []

# Sidebar
with st.sidebar:
    st.markdown("<div class='side-title'>Réglages</div>", unsafe_allow_html=True)
    top_k = st.slider("Top-k (nombre de chunks)", 1, 10, config.TOP_K)
    min_score = st.slider("Seuil de similarité minimal", 0.0, 1.0, float(config.MIN_SCORE), 0.01)
    use_web = st.checkbox(
        "Recherche web si le corpus ne suffit pas (questions sur la Tunisie)", value=config.ENABLE_WEB_FALLBACK
    )
    diagnostic = st.checkbox("Mode diagnostic (afficher les chunks récupérés)", value=False)
    if st.button("Effacer l'historique", use_container_width=True):
        st.session_state.history = []
        st.rerun()
    st.divider()
    if index_exists():
        st.success(f"Index prêt : {get_collection().count()} vecteurs")
    else:
        st.error("Index introuvable. Lancez d'abord : python scripts/ingest.py")


REASONS = {
    "low_similarity": "similarité trop faible",
    "llm_no_info": "le LLM n'a pas trouvé la réponse dans les chunks",
    "off_topic": "question sans lien avec la Tunisie",
    "web_failed": "la recherche web n'a donné aucun résultat",
    "web_no_info": "les résultats web ne contiennent pas la réponse",
}


def render_result(result: dict, show_chunks: bool) -> None:
    if result["refused"]:
        st.markdown(f"<div class='refusal'>{format_answer(result['answer'])}</div>", unsafe_allow_html=True)
        if show_chunks:
            label = REASONS.get(result["reason"], result["reason"])
            st.caption(f"Aucune source utilisée ({label}). Meilleur score : {result['top_score']:.3f}")
    else:
        if result.get("from_web"):
            st.markdown(web_notice_html(result["web_notice"]), unsafe_allow_html=True)
        st.markdown(format_answer(result["answer"]), unsafe_allow_html=True)
        urls = getattr(config, "SOURCE_URLS", {})
        st.markdown(sources_html(result["sources"], urls), unsafe_allow_html=True)
    if show_chunks:
        with st.expander("Chunks récupérés (diagnostic)", expanded=False):
            st.caption(f"Requête utilisée pour la recherche : {result.get('search_query', '')}")
            if result.get("place_filter"):
                st.caption("Recherche limitée au document : " + ", ".join(result["place_filter"]))
            for i, c in enumerate(result["chunks"], start=1):
                st.markdown(f"**[{i}]** {c['source']}, page {c['page']}, langue {c['language']}, score {c['score']:.3f}")
                st.text(c["text"])
            for i, w in enumerate(result.get("web_results", []), start=1):
                st.markdown(f"**Web [{i}]** {w['title']} ({w['url']})")
                st.text(w["snippet"])


# 1. Read the question (typed, or chosen from the suggestions) before drawing the page
typed = st.chat_input("Posez votre question à Touni (français ou anglais)")
question = typed or st.session_state.pop("pending", None)
if question:
    st.session_state.history.append({"role": "user", "content": question})

# 2. Page
st.markdown(hero_html(), unsafe_allow_html=True)

if not st.session_state.history:
    st.markdown(
        "<div class='welcome'><b>Aslema !</b> Je réponds uniquement à partir des documents du corpus, "
        "et je cite mes sources. Posez votre question ou choisissez une idée :</div>",
        unsafe_allow_html=True,
    )
    columns = st.columns(2)
    for i, suggestion in enumerate(SUGGESTIONS):
        if columns[i % 2].button(suggestion, key=f"suggestion{i}", use_container_width=True):
            st.session_state.pending = suggestion
            st.rerun()

for message in st.session_state.history:
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            st.write(message["content"])
        else:
            render_result(message["result"], diagnostic)

# 3. Answer the new question
if question:
    with st.chat_message("assistant"):
        if not index_exists():
            st.error("L'index n'existe pas encore. Lancez : python scripts/ingest.py")
        else:
            try:
                with st.spinner("Touni cherche dans les documents..."):
                    result = answer_question(question, k=top_k, min_score=min_score, allow_web=use_web)
                render_result(result, diagnostic)
                st.session_state.history.append({"role": "assistant", "result": result})
            except Exception as error:  # missing key, network error, quota
                st.error(f"Erreur : {error}")
