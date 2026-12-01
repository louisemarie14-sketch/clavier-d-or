"""Clavier d'Or — application de quiz Streamlit pour le projet CESI."""

import html
import json
from pathlib import Path

import streamlit as st

import database as db


ROOT = Path(__file__).resolve().parent
with (ROOT / "questions.json").open(encoding="utf-8") as source:
    QUESTIONS = json.load(source)

CATEGORIES = [name for name in QUESTIONS if not name.startswith("_")]
FINAL_BOSS = {
    "question": "Combien de catégories faut-il terminer dans ce jeu ?",
    "options": ["3", "5", "7"],
    "correct": 1,
    "explanation": "Le Clavier d’Or comporte cinq catégories.",
}

STEPS = []
for category_number, category in enumerate(CATEGORIES):
    for number, question in enumerate(QUESTIONS[category], start=1):
        STEPS.append(
            {
                "key": f"{category_number}:q:{number - 1}",
                "category": category,
                "type": "question",
                "number": number,
                "question": question,
                "points": 10,
            }
        )
    STEPS.append(
        {
            "key": f"{category_number}:boss",
            "category": category,
            "type": "boss",
            "number": None,
            "question": QUESTIONS["_bosses"][category],
            "points": 50,
        }
    )
STEPS.append(
    {
        "key": "final",
        "category": "Épreuve finale",
        "type": "final",
        "number": None,
        "question": FINAL_BOSS,
        "points": 100,
    }
)
TOTAL = len(STEPS)
MAX_SCORE = sum(step["points"] for step in STEPS)

st.set_page_config(page_title="Clavier d’Or | Le quiz", page_icon="✦", layout="centered")
db.initialize()

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600&display=swap');
      :root { --paper:#f7f6f2; --ink:#1b211e; --muted:#69756d; --line:#dce0d8; --sage:#466354; }
      html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background: var(--paper); color: var(--ink);
      }
      [data-testid="stAppViewContainer"] .block-container {
        max-width:860px; padding-top:2.5rem; padding-bottom:5rem;
      }
      #MainMenu, footer {visibility:hidden;}
      h1,h2,h3 {font-family:'Playfair Display',Georgia,serif!important; color:var(--ink)!important; font-weight:500!important; letter-spacing:-.035em!important;}
      h1 {font-size:clamp(2.6rem,6vw,4.6rem)!important; line-height:1.13!important;}
      h2 {font-size:2rem!important;}
      p, label, .stCaption {font-family:'DM Sans',Arial,sans-serif;}
      .brand {font:700 1.16rem 'DM Sans',Arial,sans-serif; letter-spacing:-.04em;
              border-bottom:1px solid var(--line); padding:0 0 23px; margin-bottom:49px;}
      .brand .diamond{display:inline-block;width:10px;height:10px;background:var(--sage);transform:rotate(45deg);margin-right:15px;}
      .eyebrow {color:var(--sage);text-transform:uppercase;letter-spacing:.18em;font:700 .72rem 'DM Sans',Arial,sans-serif;margin-bottom:10px;}
      .muted {color:var(--muted);max-width:620px;line-height:1.8;font-size:1.06rem;margin-top:8px;}
      .stats {display:grid;grid-template-columns:repeat(3,1fr);gap:18px;border-top:1px solid var(--line);padding-top:23px;margin-top:54px;}
      .stats strong {font:400 2rem Georgia,serif;display:block;margin-bottom:5px;}
      .stats span {color:var(--muted);font-size:.8rem;}
      .question-label {color:var(--sage);font-size:.76rem;letter-spacing:.1em;text-transform:uppercase;font-weight:700;}
      .divider {height:1px;background:var(--line);margin:18px 0 28px;}
      [data-testid="stMetric"] {border-bottom:1px solid var(--line);padding-bottom:10px;}
      [data-testid="stMetricLabel"] {color:var(--muted)!important;}
      [data-testid="stMetricValue"] {font-family:Georgia,serif!important;color:var(--ink)!important;}
      .stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
        background:var(--ink)!important;color:white!important;border:1px solid var(--ink)!important;border-radius:2px!important;
      }
      .stButton > button, .stFormSubmitButton > button {
        min-height:3rem;border:1px solid var(--ink);border-radius:2px;
        font-weight:600;background:transparent;color:var(--ink);
      }
      .stButton > button:hover, .stFormSubmitButton > button:hover {
        border-color:var(--sage)!important;color:var(--sage)!important;
      }
      .stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {
        background:var(--sage)!important;color:white!important;
      }
      [data-testid="stProgressBar"] > div > div {background:var(--sage)!important;}
      .stRadio [data-testid="stWidgetLabel"] {font-size:.82rem!important;}
      [data-testid="stForm"] {border:1px solid var(--line);border-radius:2px;}
      .answer-note {border-left:2px solid var(--sage);padding:10px 0 10px 22px;margin:25px 0;color:var(--ink);}
      .answer-note small {color:var(--muted);}
      @media(max-width:600px){.brand{margin-bottom:30px}.stats{gap:7px}.stats strong{font-size:1.5rem}}
    </style>
    """,
    unsafe_allow_html=True,
)


def clean(text):
    """Échapper le texte de données avant de l'insérer dans le HTML."""
    return html.escape(str(text), quote=True)


def go(page):
    st.session_state.page = page
    st.rerun()


def activate_game(game_id):
    st.session_state.game_id = game_id
    st.session_state.pop("review", None)
    go("game")


def brand():
    st.markdown('<div class="brand"><i class="diamond"></i>Clavier d’Or</div>', unsafe_allow_html=True)


def show_home():
    st.markdown('<div class="eyebrow">Le jeu de connaissances</div>', unsafe_allow_html=True)
    st.title("La curiosité fait la différence.")
    st.markdown(
        '<p class="muted">Cinq disciplines. Cent questions. Une seule ambition : '
        'aller jusqu’au bout du Clavier d’Or.</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="stats"><div><strong>05</strong><span>Disciplines</span></div>'
        f'<div><strong>100</strong><span>Questions</span></div>'
        f'<div><strong>06</strong><span>Épreuves de boss</span></div></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    st.subheader("Commencer")
    with st.form("create_game"):
        name = st.text_input("Votre prénom ou pseudonyme", max_chars=50)
        submitted = st.form_submit_button("Commencer une nouvelle partie", type="primary", use_container_width=True)
    if submitted:
        try:
            activate_game(db.start_game(name))
        except ValueError as exc:
            st.error(str(exc))

    games = db.get_active_games()
    if games:
        st.write("")
        st.subheader("Reprendre une partie")
        labels = {
            f"{game['name']} · {game['progress']}/{TOTAL} étapes · {game['score']} points · partie {game['id']}": game["id"]
            for game in games
        }
        selected = st.selectbox("Parties sauvegardées", list(labels))
        if st.button("Continuer cette partie", use_container_width=True):
            activate_game(labels[selected])
    st.write("")
    first, second = st.columns(2)
    with first:
        if st.button("Voir le classement", use_container_width=True):
            go("ranking")
    with second:
        if st.button("À propos du projet", use_container_width=True):
            go("about")


def show_game():
    game_id = st.session_state.get("game_id")
    game = db.get_game(game_id) if game_id is not None else None
    if game is None:
        st.warning("Aucune partie sélectionnée.")
        if st.button("Retour à l’accueil"):
            go("home")
        return

    answers = db.get_answers(game_id)
    completed_keys = {answer["step_key"] for answer in answers}
    next_index = next((index for index, step in enumerate(STEPS) if step["key"] not in completed_keys), TOTAL)

    # Un court écran de correction reste affiché après l'enregistrement de la réponse.
    # La vraie progression est déjà sauvée dans SQLite.
    review = st.session_state.get("review")
    showing_review = (
        review is not None
        and review.get("game_id") == game_id
        and review.get("index") == next_index - 1
        and 0 <= review.get("index", -1) < TOTAL
        and STEPS[review["index"]]["key"] in completed_keys
    )
    if not showing_review:
        st.session_state.pop("review", None)
        review = None
    index = review["index"] if showing_review else next_index

    if index == TOTAL:
        correct = sum(bool(answer["is_correct"]) for answer in answers)
        st.markdown('<div class="eyebrow">Parcours terminé</div>', unsafe_allow_html=True)
        st.title("Un parcours accompli.")
        st.markdown(
            f'<p class="muted">Bravo, {clean(game["name"])}. Vous avez terminé les cinq disciplines.</p>',
            unsafe_allow_html=True,
        )
        first, second = st.columns(2)
        first.metric("Votre score", f"{game['score']} / {MAX_SCORE}")
        second.metric("Bonnes réponses", f"{correct} / {TOTAL}")
        if st.button("Consulter le classement", type="primary", use_container_width=True):
            go("ranking")
        if st.button("Retour à l’accueil", use_container_width=True):
            go("home")
        return

    step = STEPS[index]
    question = step["question"]
    st.markdown(
        f'<div class="eyebrow">{clean(step["category"])}</div>',
        unsafe_allow_html=True,
    )
    first, second = st.columns(2)
    first.metric("Progression", f"{index + 1} / {TOTAL}")
    second.metric("Score", f"{game['score']} / {MAX_SCORE}")
    st.progress(index / TOTAL)

    if step["type"] == "question":
        label = f"Question {step['number']} sur 20"
    elif step["type"] == "boss":
        label = "Boss de catégorie · 50 points"
    else:
        label = "Épreuve finale · 100 points"
    st.markdown(f'<p class="question-label">{clean(label)}</p>', unsafe_allow_html=True)
    st.subheader(question["question"])

    if showing_review:
        is_correct = review["correct"]
        correct_option = question["options"][question["correct"]]
        if is_correct:
            st.success(f"Bonne réponse · +{step['points']} points")
        else:
            st.error("Réponse incorrecte")
            st.write(f"**Réponse attendue :** {correct_option}")
        if question.get("explanation"):
            st.markdown(
                f'<div class="answer-note">{clean(question["explanation"])}</div>',
                unsafe_allow_html=True,
            )
        caption = "Voir le résultat final" if next_index == TOTAL else "Question suivante"
        if st.button(caption, type="primary", use_container_width=True):
            st.session_state.pop("review", None)
            st.rerun()
    else:
        with st.form(f"answer_{game_id}_{step['key']}"):
            selected = st.radio(
                "Choisissez une réponse",
                range(len(question["options"])),
                format_func=lambda value: f"{chr(65 + value)}. {question['options'][value]}",
                index=None,
            )
            submitted = st.form_submit_button("Valider la réponse", type="primary", use_container_width=True)
        if submitted:
            if selected is None:
                st.warning("Choisissez une réponse avant de valider.")
            else:
                stored = db.save_answer(
                    game_id,
                    step["key"],
                    step["category"],
                    question["question"],
                    selected,
                    question["correct"],
                    step["points"],
                    is_final=step["type"] == "final",
                )
                if stored:
                    st.session_state.review = {
                        "game_id": game_id,
                        "index": index,
                        "correct": selected == question["correct"],
                    }
                st.rerun()

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    if st.button("Sauvegarder et retourner à l’accueil"):
        st.session_state.pop("review", None)
        go("home")


def show_ranking():
    st.markdown('<div class="eyebrow">Résultats</div>', unsafe_allow_html=True)
    st.title("Le classement.")
    rows = db.leaderboard()
    if rows:
        st.dataframe(
            [
                {"Rang": index, "Joueur": row["name"], "Score": row["score"]}
                for index, row in enumerate(rows, start=1)
            ],
            hide_index=True,
            use_container_width=True,
        )
    else:
        st.info("Aucune partie terminée pour le moment.")

    st.subheader("Historique des parties")
    history = db.history()
    if history:
        st.dataframe(
            [
                {
                    "Joueur": row["name"],
                    "Score": row["score"],
                    "Statut": "Terminée" if row["status"] == "completed" else "En cours",
                    "Progression": f"{row['answered']}/{TOTAL}",
                }
                for row in history
            ],
            hide_index=True,
            use_container_width=True,
        )
    if st.button("Retour à l’accueil", use_container_width=True):
        go("home")


def show_about():
    st.markdown('<div class="eyebrow">Le projet</div>', unsafe_allow_html=True)
    st.title("Apprendre. Réfléchir. Progresser.")
    st.markdown(
        "Clavier d’Or est un jeu de connaissances conçu pour un projet pédagogique CESI. "
        "Il réunit les disciplines Algorithmes, Métiers de l’informatique, Logique, "
        "Culture générale et Anglais."
    )
    st.write("**Règles :** 10 points par question juste, 50 points par boss de catégorie "
             "et 100 points pour le boss final.")
    st.write(f"**Score maximal :** {MAX_SCORE} points.")
    st.write("**Technique :** Python, Streamlit, SQLite et un fichier JSON pour les questions.")
    st.info(
        "La version hébergée avec SQLite est une démonstration : les données locales "
        "peuvent disparaître lors du redémarrage du serveur. Une base hébergée "
        "sera nécessaire pour conserver les classements durablement en ligne."
    )
    if st.button("Retour à l’accueil", use_container_width=True):
        go("home")


brand()
page = st.session_state.get("page", "home")
if page == "home":
    show_home()
elif page == "game":
    show_game()
elif page == "ranking":
    show_ranking()
elif page == "about":
    show_about()
else:
    go("home")
