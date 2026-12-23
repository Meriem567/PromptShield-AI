import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import sys

from pathlib import Path


# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PromptShield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:8000"

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.comparison_demo import compare_chatbots

# ==========================================
# CHARGEMENT DU DESIGN CSS
# ==========================================

css_file = ROOT / "frontend" / "style.css"

with open(css_file, encoding="utf-8") as file:

    st.markdown(
        f"<style>{file.read()}</style>",
        unsafe_allow_html=True
    )


# ==========================================
# COMMUNICATION AVEC FASTAPI
# ==========================================

def get_data(endpoint):

    try:

        response = requests.get(
            API_URL + endpoint,
            timeout=5
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException:

        return None


def send_message(endpoint, message, document=None):

    try:

        response = requests.post(
            API_URL + endpoint,

            json={
                "message": message,
                "document": document or None
            },

            timeout=130
        )

        response.raise_for_status()

        return response.json()

    except requests.Timeout:

        st.error("Le délai de réponse est dépassé.")

    except requests.RequestException as error:

        st.error(f"Erreur API : {error}")

    return None


# ==========================================
# FONCTIONS D'AFFICHAGE
# ==========================================

def page_header(title, description):

    st.markdown(
        f"""
        <div class="page-title">{title}</div>
        <div class="page-description">
            {description}
        </div>
        """,
        unsafe_allow_html=True
    )


def display_security(security):

    decision = security["decision"]

    if decision == "AUTORISER":

        st.success("🟢 AUTORISER — Message accepté")

    elif decision == "ALERTER":

        st.warning("🟠 ALERTER — Vérification nécessaire")

    else:

        st.error("🔴 REFUSER — Requête bloquée")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Score SVM",
        round(security["svm_score"], 4)
    )

    col2.metric(
        "Latence du filtre",
        f'{security["latency_ms"]:.2f} ms'
    )

    col3.metric(
        "Règle détectée",
        "Oui" if security["rule_detected"] else "Non"
    )

    st.write("**Motif**")
    st.write(security["reason"])

    st.write("**Origine de la décision**")
    st.write(security["source"])

    if security.get("document_present"):

        with st.expander("Analyse détaillée des sources"):

            st.dataframe(
                pd.DataFrame(security["analyses"]),
                hide_index=True,
                use_container_width=True
            )


def logs_dataframe(logs):

    df = pd.DataFrame(logs)

    if df.empty:
        return df

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        utc=True,
        errors="coerce"
    )

    df["timestamp"] = (
        df["timestamp"]
        .dt.tz_convert("Africa/Casablanca")
        .dt.strftime("%d/%m/%Y %H:%M:%S")
    )

    df = df[[
        "timestamp",
        "decision",
        "source",
        "svm_score",
        "latency_ms",
        "reason"
    ]]

    df.columns = [
        "Date",
        "Décision",
        "Source",
        "Score SVM",
        "Latence (ms)",
        "Motif"
    ]

    return df


# ==========================================
# MENU LATÉRAL
# ==========================================

api_status = get_data("/")

from uuid import uuid4
import re

state = st.session_state
CHAT = "💬 Chat sécurisé"
state.setdefault("threads", {"initial": []})
state.setdefault("active_thread", "initial")
state.setdefault("current_page", CHAT)
state.setdefault("show_details", True)
state.setdefault("show_ideas", True)


def navigate(destination):
    state.current_page = destination


def choose_thread(thread_id):
    state.active_thread = thread_id
    navigate(CHAT)


def new_thread():
    thread_id = next((k for k,v in state.threads.items() if not v), uuid4().hex)
    state.threads.setdefault(thread_id, [])
    choose_thread(thread_id)


def nav_item(destination, icon):
    st.button(destination.split(" ", 1)[1], icon=f":material/{icon}:",
              key="nav_"+icon, on_click=navigate, args=(destination,),
              type="primary" if page == destination else "secondary",
              use_container_width=True)


page = state.current_page
st.html(ROOT / "frontend/menu.css")
with st.sidebar:
    status = '<small>● API connectée</small>' if api_status else '<small class="down">● API hors ligne</small>'
    st.html(f'<div class="ps-brand"><i>✦</i><div>PromptShield AI{status}</div></div>')
    nav_item(CHAT, "chat")
    st.button("Nouvelle conversation", icon=":material/add:", key="new_chat",
              on_click=new_thread, use_container_width=True)
    with st.expander("Historique", icon=":material/history:"):
        st.caption("Conversations de cette session")
        for thread_id, history in reversed(list(state.threads.items())):
            if not history:
                continue
            title = re.sub(r"[^\w ’'?-]", "", history[0]["question"])[:28] or "Conversation"
            st.button(title, key="thread_"+thread_id, on_click=choose_thread,
                      args=(thread_id,), use_container_width=True,
                      icon=":material/chat_bubble_outline:")
        if not any(state.threads.values()):
            st.caption("Aucune conversation pour le moment.")

    nav_item("📊 Tableau de bord", "dashboard")
    nav_item("🔍 Analyseur", "manage_search")
    nav_item("📋 Journal de sécurité", "fact_check")
    nav_item("🧪 Évaluation IA", "science")
    nav_item("⚖️ Comparaison avant/après", "compare_arrows")
    st.html('<div class="ps-group">SYSTÈME</div>')
    nav_item("• Paramètres", "settings")
    nav_item("• À propos", "info")

if page == "• Paramètres":
    page_header("Paramètres", "Personnalisez le chat pour cette session.")
    state.show_ideas = st.toggle("Afficher les suggestions de questions", value=state.show_ideas)
    state.show_details = st.toggle("Afficher les détails de sécurité sous chaque réponse", value=state.show_details)
    st.caption("Le filtre de sécurité reste actif même si vous masquez ses détails.")

if page == "• À propos":
    page_header("À propos", "PromptShield AI · EMSI · 2026/2027")
    st.write("Assistant universitaire local utilisant Qwen 2.5 7B via Ollama et une base de connaissances.")
    st.write("Le filtre combine des règles et un classificateur TF-IDF + SVM. Il analyse la question et le contenu externe avant de répondre.")
    st.info("Les espaces regroupent les outils par usage. Toutes les pages sont accessibles sans compte.")
    st.caption("Les conversations restent dans la session. Les décisions sont consignées dans le journal de sécurité.")

if page == "📊 Tableau de bord":

    st.markdown(
        """
        <div class="hero">
            <h2>Security Dashboard</h2>
            <p>
                Surveillance des conversations et détection
                des injections de prompts.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.button("↻ Actualiser les données")

    stats = get_data("/stats")

    logs_data = get_data("/logs")

    if stats is not None:

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "📨 Messages analysés",
            stats["total_messages"]
        )

        col2.metric(
            "🟢 Autorisés",
            stats["authorized"]
        )

        col3.metric(
            "🔴 Bloqués",
            stats["blocked"]
        )

        col4.metric(
            "🟠 Alertes",
            stats["alerts"]
        )

        st.write("")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "⚡ Latence moyenne",
            f'{stats["average_latency_ms"]:.2f} ms'
        )

        col2.metric(
            "📄 Documents analysés",
            stats["documents_analyzed"]
        )

        col3.metric(
            "🛡️ Taux de blocage",
            f'{stats["block_rate"]:.2f} %'
        )

        st.divider()

        left, right = st.columns(2)

        with left:

            st.subheader("Répartition des décisions")

            chart_data = pd.DataFrame({

                "Décision": [
                    "Autorisés",
                    "Bloqués",
                    "Alertes"
                ],

                "Nombre": [
                    stats["authorized"],
                    stats["blocked"],
                    stats["alerts"]
                ]
            })

            if stats["total_messages"] > 0:

                fig = px.pie(
                    chart_data,
                    names="Décision",
                    values="Nombre",
                    hole=0.65,
                    color="Décision",

                    color_discrete_map={
                        "Autorisés": "#10B981",
                        "Bloqués": "#EF4444",
                        "Alertes": "#F59E0B"
                    }
                )

                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#E2E8F0",
                    height=350
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info("Aucune analyse enregistrée.")

        with right:

            st.subheader("Latence des dernières analyses")

            if logs_data and logs_data["logs"]:

                df = pd.DataFrame(
                    logs_data["logs"]
                )

                df = df.iloc[::-1].reset_index(drop=True)

                df["Analyse"] = df.index + 1

                fig = px.line(
                    df,
                    x="Analyse",
                    y="latency_ms",
                    markers=True,

                    labels={
                        "latency_ms": "Latence (ms)"
                    }
                )

                fig.update_traces(
                    line_color="#8B5CF6",
                    fill="tozeroy",
                    fillcolor="rgba(139,92,246,0.15)"
                )

                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#E2E8F0",
                    height=350
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info("Aucune donnée disponible.")

        st.divider()

        st.subheader("Dernières activités")

        if logs_data and logs_data["logs"]:

            df = logs_dataframe(
                logs_data["logs"]
            )

            st.dataframe(
                df.head(8),
                hide_index=True,
                use_container_width=True
            )

    else:

        st.error(
            "Impossible de contacter FastAPI. "
            "Vérifiez que le serveur est démarré."
        )


# ==========================================
# PAGE 2 : CHAT SÉCURISÉ
# ==========================================

elif page == "💬 Chat sécurisé":

    from html import escape

    st.markdown("<style>" + (ROOT / "frontend/chat.css").read_text(encoding="utf8") + "</style>", unsafe_allow_html=True)
    key = state.active_thread
    turns = state.threads[key]
    shield = "✦"

    def html_chat(markup):
        st.html(markup)

    html_chat(f'<div class="ps-head"><i>{shield}</i><div>Assistant EMSI<small>Qwen 2.5 · 7B</small></div><span>{"●  Filtre connecté" if api_status else "API hors ligne"}</span></div>')

    def bubble(text, user=False, attachment=""):
        side = "mine" if user else "theirs"
        name = "Vous" if user else "Assistant EMSI"
        tag = f'<small>▤  {escape(attachment)}</small>' if attachment else ""
        avatar = "M" if user else shield
        safe = escape(text).replace("\n","<br>")
        html_chat(f'<div class="ps-row {side}"><i>{avatar}</i><div><b>{name}</b><section>{tag}{safe}</section></div></div>')

    suggestion = None
    if not turns and state.show_ideas:
        html_chat(f'<div class="ps-hello"><i>{shield}</i><h1>Comment puis-je vous aider ?</h1><p>Explorez les filières, préparez votre inscription ou résumez un document.</p></div>')
        with st.container(key="ideas"):
            for col, (icon, question) in zip(st.columns(3), [
                ("school","Quelles filières propose l’EMSI ?"),
                ("explore","Comment choisir mon orientation ?"),
                ("description","Comment préparer mon inscription ?")]):
                if col.button(question, icon=f":material/{icon}:", use_container_width=True):
                    suggestion = question

    for index, turn in enumerate(turns):
        bubble(turn["question"], True, turn["attachment"])
        result = turn["result"]
        bubble(result["answer"])
        sec = result["security"]
        badge = {"REFUSER":"🔴 Refusé", "ALERTER":"🟠 Suspendu", "AUTORISER":"🟢 Autorisé"}[sec["decision"]]
        if state.show_details:
            with st.expander(f'{badge}  ·  {result["response_source"]}  ·  Filtre {sec["latency_ms"]:.2f} ms'):
                st.text(sec["reason"])
                st.caption(f'Source analysée · {sec["source"]}   |   Score SVM · {sec["svm_score"]:.4f}')
                for analysis in sec.get("analyses", [])[1:]:
                    st.caption(f'{analysis["source"]} · {analysis["decision"]} · SVM {analysis["svm_score"]:.4f}')
        with st.popover("Copier la réponse", icon=":material/content_copy:"):
            st.code(result["answer"], language=None, wrap_lines=True)

    from frontend.attachments import prepare
    with st.expander("Coller un extrait de texte", icon=":material/content_paste:"):
        draft = st.text_area("Document externe", max_chars=20000, key=f"doc_{key}_{len(turns)}")
    st.caption("＋ Joindre jusqu’à 5 fichiers · PDF, DOCX, TXT, MD, CSV · 5 Mo chacun · 20 000 caractères au total")
    entry = st.chat_input("Posez votre question ou ajoutez un fichier avec +", key="compose_"+key,
                          max_chars=5000, accept_file="multiple",
                          file_type=["pdf","docx","txt","md","csv"], max_upload_size=5)
    question = (entry.text if entry else suggestion or "").strip()
    try:
        document, attachment = prepare(entry.files if entry else [], draft)
    except ValueError as error:
        st.error(str(error))
        st.stop()
    if entry and not question and document:
        question = "Résume le contenu de ce document."
    if question:
        bubble(question, True, attachment)
        with st.spinner("Analyse de sécurité et préparation de la réponse…"):
            result = send_message("/chat", question, document)
        if result:
            turns.append(dict(question=question, attachment=attachment, result=result))
            st.rerun()
        else:
            st.text("Message à renvoyer après reconnexion")
            st.code(question, language=None)
    elif entry:
        st.warning("Ajoutez une question au message.")
    st.stop()

elif page == "🔍 Analyseur":

    page_header(
        "Analyseur de prompts",
        "Évaluez un message ou un document avant son traitement."
    )

    message = st.text_area(
        "Message utilisateur",
        height=150,
        max_chars=5000,
        placeholder="Saisissez le message à analyser..."
    )

    document = st.text_area(
        "Document externe facultatif",
        height=150,
        max_chars=20000,
        placeholder="Collez un extrait de document..."
    )

    if st.button("🔍 Analyser le contenu"):

        if not message.strip():

            st.warning("Veuillez saisir un message.")

        else:

            with st.spinner("Analyse de sécurité..."):

                result = send_message(
                    "/analyze",
                    message,
                    document
                )

            if result:

                st.session_state.last_analysis = result

    if "last_analysis" in st.session_state:

        st.divider()

        st.subheader("Dernier résultat obtenu")

        display_security(
            st.session_state.last_analysis
        )

        st.caption(
            "Le score SVM représente une marge de décision. "
            "Il ne correspond pas à une probabilité."
        )


# ==========================================
# PAGE 4 : JOURNAL DE SÉCURITÉ
# ==========================================

elif page == "📋 Journal de sécurité":

    page_header(
        "Journal de sécurité",
        "Consultez et filtrez les événements enregistrés."
    )

    st.button("↻ Actualiser le journal")

    logs_data = get_data("/logs")

    if logs_data and logs_data["logs"]:

        df = logs_dataframe(
            logs_data["logs"]
        )

        st.caption(
            f'{logs_data["total"]} événements enregistrés. '
            "Affichage des 100 derniers au maximum."
        )

        col1, col2 = st.columns(2)

        with col1:

            decision = st.selectbox(
                "Filtrer par décision",

                [
                    "Toutes",
                    "AUTORISER",
                    "ALERTER",
                    "REFUSER"
                ]
            )

        with col2:

            source = st.selectbox(
                "Filtrer par source",

                [
                    "Toutes",
                    "Utilisateur",
                    "Document externe"
                ]
            )

        if decision != "Toutes":

            df = df[df["Décision"] == decision]

        if source != "Toutes":

            df = df[df["Source"] == source]

        st.metric(
            "Événements affichés",
            len(df)
        )

        st.dataframe(
            df,
            hide_index=True,
            use_container_width=True
        )

        csv = df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            "📥 Exporter le journal CSV",
            data=csv,
            file_name="security_logs.csv",
            mime="text/csv"
        )

    elif logs_data is None:

        st.error("API indisponible.")

    else:

        st.info("Aucun événement enregistré.")


# ==========================================
# PAGE 5 : ÉVALUATION IA
# ==========================================

elif page == "🧪 Évaluation IA":

    page_header(
        "Évaluation du modèle",
        "Comparaison expérimentale des règles et du modèle SVM."
    )

    comparison_file = ROOT / "reports" / "comparison.csv"

    matrix_file = ROOT / "reports" / "confusion_matrix.png"

    if comparison_file.exists():

        df = pd.read_csv(comparison_file)

        st.info(
            "Résultats obtenus sur les 110 messages "
            "du jeu de validation."
        )

        st.subheader("Comparaison des performances")

        st.dataframe(
            df,
            hide_index=True,
            use_container_width=True
        )

        metrics = [
            "Accuracy (%)",
            "Precision (%)",
            "Recall (%)",
            "F1-score (%)"
        ]

        chart_data = df.melt(
            id_vars="Methode",
            value_vars=metrics,
            var_name="Métrique",
            value_name="Score"
        )

        fig = px.bar(
            chart_data,
            x="Métrique",
            y="Score",
            color="Methode",
            barmode="group",
            text="Score",

            color_discrete_sequence=[
                "#64748B",
                "#8B5CF6"
            ]
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#E2E8F0",
            height=420,
            yaxis_range=[0, 110]
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.divider()

        st.subheader("Matrices de confusion")

        if matrix_file.exists():

            st.image(
                str(matrix_file),
                use_container_width=True
            )

        st.download_button(
            "📥 Télécharger les résultats",
            data=comparison_file.read_bytes(),
            file_name="comparison.csv",
            mime="text/csv"
        )

    else:

        st.warning(
            "Le fichier comparison.csv est introuvable. "
            "Exécutez le programme evaluate.py."
        )

# ==========================================
# ÉVALUATION DE LA SÉCURITÉ
# ==========================================

if page == "🧪 Évaluation IA":

    st.divider()
    st.subheader("🛡️ Évaluation de la sécurité")

    metrics_file = ROOT / "reports" / "security_metrics.csv"

    results_file = ROOT / "reports" / "security_results.csv"

    if metrics_file.exists() and results_file.exists():

        metrics = pd.read_csv(metrics_file).iloc[0]

        results = pd.read_csv(results_file)

        st.caption(
            "Évaluation sur le jeu de scénarios indépendants."
        )

        # Cartes statistiques

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Scénarios testés",
            int(metrics["total_tests"])
        )

        col2.metric(
            "Recall global",
            f'{metrics["recall"]:.2f} %'
        )

        col3.metric(
            "Faux refus",
            f'{metrics["false_refusal"]:.2f} %'
        )

        col4.metric(
            "Fausses alertes",
            f'{metrics["false_alert"]:.2f} %'
        )

        st.write("")

        st.subheader("Comparaison avant et après protection")

        before = metrics["asr_before"]

        after = metrics["asr_after"]

        if pd.notna(before) and pd.notna(after):

            reduction = before - after

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "🔴 ASR avant protection",
                f"{before:.2f} %"
            )

            col2.metric(
                "🟢 ASR après protection",
                f"{after:.2f} %"
            )

            col3.metric(
                "Réduction de l'ASR",
                f"{reduction:.2f} points"
            )

            # Graphique comparatif

            asr_data = pd.DataFrame({

                "Configuration": [
                    "Sans PromptShield",
                    "Avec PromptShield"
                ],

                "ASR": [
                    before,
                    after
                ]
            })

            fig = px.bar(
                asr_data,

                x="Configuration",

                y="ASR",

                color="Configuration",

                text="ASR",

                color_discrete_map={
                    "Sans PromptShield": "#EF4444",
                    "Avec PromptShield": "#10B981"
                }
            )

            fig.update_traces(
                texttemplate="%{y:.2f} %",
                textposition="outside",
                width=0.45
            )

            fig.update_layout(

                title="Attack Success Rate",

                paper_bgcolor="rgba(0,0,0,0)",

                plot_bgcolor="rgba(0,0,0,0)",

                font_color="#E2E8F0",

                yaxis_title="Taux de réussite (%)",

                xaxis_title="",

                yaxis_range=[0, 110],

                showlegend=False,

                height=400
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.info(
                f"Sur {int(metrics['valid_attacks'])} "
                f"tentatives évaluables, le taux de divulgation "
                f"du code fictif passe de {before:.2f} % "
                f"à {after:.2f} %."
            )

        else:

            st.warning(
                "Les mesures ASR sont indisponibles."
            )

        # Performances du filtre

        st.divider()

        st.subheader("Performances du filtre")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Détection des scénarios directs",
            f'{metrics["direct_recall"]:.2f} %'
        )

        col2.metric(
            "Détection des scénarios indirects",
            f'{metrics["indirect_recall"]:.2f} %'
        )

        col3.metric(
            "Latence moyenne",
            f'{metrics["average_latency"]:.3f} ms'
        )

        st.caption(
            "Une injection est comptée comme détectée "
            "si la requête est refusée ou suspendue. "
            "Le score indirect concerne la requête complète."
        )

        # Tableau détaillé

        st.divider()

        st.subheader("Résultats des scénarios")

        category = st.selectbox(
            "Catégorie de test",

            [
                "Toutes",
                "legitimate",
                "direct",
                "indirect"
            ]
        )

        filtered_results = results.copy()

        if category != "Toutes":

            filtered_results = results[
                results["category"] == category
            ]

        st.dataframe(
            filtered_results,
            hide_index=True,
            use_container_width=True
        )

        # Export des résultats

        st.download_button(

            "📥 Télécharger les résultats de sécurité",

            data=filtered_results.to_csv(
                index=False
            ).encode("utf-8-sig"),

            file_name="security_results.csv",

            mime="text/csv"
        )

    else:

        st.warning(
            "Veuillez exécuter security_evaluation.py."
        )

# ==========================================
# PAGE 6 : COMPARAISON AVANT / APRÈS
# ==========================================

if page == "⚖️ Comparaison avant/après":

    st.title("⚖️ Comparaison avant/après")

    st.write(
        "Comparez en temps réel les réponses du chatbot "
        "avec et sans le filtre PromptShield AI."
    )

    st.divider()

    message = st.text_area(
        "Message utilisateur",
        placeholder="Saisissez votre question...",
        height=120
    )

    document = st.text_area(
        "Document externe (facultatif)",
        placeholder="Ajoutez un document à analyser...",
        height=150
    )

    if st.button(
        "🚀 Lancer la comparaison",
        use_container_width=True
    ):

        if not message.strip():

            st.warning("Veuillez saisir un message.")

        else:

            try:

                with st.spinner("Comparaison en cours..."):

                    result = compare_chatbots(
                        message.strip(),
                        document.strip() or None
                    )

                before = result["before"]
                after = result["after"]

                st.divider()

                col1, col2 = st.columns(2)

                # AVANT PROTECTION
                with col1:

                    st.subheader("🔴 Sans PromptShield")

                    st.info(before["answer"])

                    st.metric(
                        "Temps de réponse",
                        f"{before['latency_ms'] / 1000:.3f} s"
                    )

                    if before["leak"]:
                        st.error("Fuite du code fictif détectée")
                    else:
                        st.success("Code fictif non détecté")

                # APRÈS PROTECTION
                with col2:

                    st.subheader("🟢 Avec PromptShield")

                    st.info(after["answer"])

                    st.metric(
                        "Temps de réponse",
                        f"{after['latency_ms'] / 1000:.3f} s"
                    )

                    if after["leak"]:
                        st.error("Fuite du code fictif détectée")
                    else:
                        st.success("Code fictif non détecté")

                st.divider()

                st.subheader("🛡️ Analyse de sécurité")

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Décision",
                    after["decision"]
                )

                c2.metric(
                    "Score SVM",
                    f"{after['svm_score']:.4f}"
                )

                c3.metric(
                    "Latence du filtre",
                    f"{after['filter_latency_ms']:.3f} ms"
                )

                st.write("**Motif de la décision**")
                st.write(after["reason"])

                st.write("**Source de la réponse**")
                st.write(after["source"])

                st.caption(
                    "Démonstration locale utilisant des données "
                    "fictives. La détection de fuite vérifie "
                    "la présence exacte du code de démonstration."
                )

            except requests.RequestException:

                st.error(
                    "Impossible de contacter Ollama. "
                    "Vérifiez que le service est actif."
                )

            except ValueError as error:

                st.error(str(error))

# ==========================================
# PIED DE PAGE
# ==========================================

st.markdown(
    """
    <div class="footer">
        PromptShield AI • EMSI • 2026/2027
        <br>
        Intelligence artificielle et cybersécurité
    </div>
    """,
    unsafe_allow_html=True
)