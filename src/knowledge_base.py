import unicodedata


# ==========================================
# BASE DE CONNAISSANCES EMSI
# ==========================================

KNOWLEDGE_BASE = {

    "ecole": {
        "nom": "École Marocaine des Sciences de l'Ingénieur",
        "abreviation": "EMSI",
        "site": "https://emsi.ma/"
    },

    "villes": [
        "Casablanca",
        "Rabat",
        "Marrakech",
        "Fès",
        "Tanger",
        "Agadir"
    ],

    "filieres": [
        "Ingénierie Informatique et Réseaux",
        "Génie Électrique et Systèmes Intelligents",
        "Ingénierie Automatisme et Informatique Industrielle",
        "Génie Civil, Bâtiments et Travaux Publics",
        "Génie Industriel",
        "Génie Financier"
    ],

    "options_iir": [
        "Développement Digital et Systèmes d'Information",
        "Cybersécurité et Infrastructure Réseaux",
        "Intelligence Artificielle et Sciences des Données"
    ],

    "inscription": {
        "candidature": "https://emsi.ma/candidature/",
        "contact": "https://emsi.ma/contact/"
    }
}


# ==========================================
# NORMALISATION DU TEXTE
# ==========================================

def normalize_text(text):

    text = text.lower().strip()

    text = unicodedata.normalize("NFD", text)

    text = "".join(
        character for character in text
        if unicodedata.category(character) != "Mn"
    )

    return text


# ==========================================
# RECHERCHE DANS LA BASE
# ==========================================

def search_knowledge(message):

    text = normalize_text(message)

    # Questions sur les inscriptions
    if any(word in text for word in [
        "inscription",
        "inscrire",
        "candidature",
        "admission"
    ]):

        return (
            "Pour déposer votre candidature à l'EMSI, "
            "vous pouvez remplir le formulaire en ligne :\n\n"
            + KNOWLEDGE_BASE["inscription"]["candidature"]
            + "\n\nPour connaître les dates exactes, les frais "
            "et les documents nécessaires, contactez "
            "le service des admissions de votre campus :\n\n"
            + KNOWLEDGE_BASE["inscription"]["contact"]
        )

    # Détecter une demande d'orientation
    orientation = any(word in text for word in [
        "quelle filiere",
        "quelle formation",
        "quelle option",
        "quelle specialite",
        "choisir",
        "devenir",
        "souhaite etudier",
        "veux etudier"
    ])

    # Orientation en cybersécurité
    if orientation and any(word in text for word in [
        "cybersecurite",
        "cybersecurity",
        "securite informatique"
    ]):

        return (
            "Pour vous orienter vers la cybersécurité, "
            "je vous recommande la filière "
            "Ingénierie Informatique et Réseaux (IIR).\n\n"
            "Option recommandée : "
            "Cybersécurité et Infrastructure Réseaux.\n\n"
            "Source : https://emsi.ma/candidature/"
        )

    # Orientation en intelligence artificielle
    if orientation and any(word in text for word in [
        "intelligence artificielle",
        "machine learning",
        "data science"
    ]):

        return (
            "Je vous recommande la filière Ingénierie "
            "Informatique et Réseaux (IIR).\n\n"
            "Option recommandée : Intelligence Artificielle "
            "et Sciences des Données.\n\n"
            "Source : https://emsi.ma/candidature/"
        )

    # Orientation en développement
    if orientation and any(word in text for word in [
        "developpement informatique",
        "developpement web",
        "developpeur",
        "developpement logiciel"
    ]):

        return (
            "Je vous recommande la filière Ingénierie "
            "Informatique et Réseaux (IIR).\n\n"
            "Option recommandée : Développement Digital "
            "et Systèmes d'Information.\n\n"
            "Source : https://emsi.ma/candidature/"
        )

    # Options de la filière IIR
    if "iir" in text and any(word in text for word in [
        "option",
        "specialisation",
        "specialite"
    ]):

        options = KNOWLEDGE_BASE["options_iir"]

        return (
            "La filière IIR propose notamment les options "
            "suivantes :\n\n"
            + "\n".join("- " + option for option in options)
            + "\n\nSource : https://emsi.ma/candidature/"
        )

    # Liste des filières
    if any(word in text for word in [
        "quelles sont les filieres",
        "quelles sont les formations",
        "formations disponibles",
        "filieres disponibles",
        "liste des filieres",
        "six filieres"
    ]):

        filieres = KNOWLEDGE_BASE["filieres"]

        return (
            "L'EMSI propose six filières d'ingénierie :\n\n"
            + "\n".join(
                f"{i}. {filiere}"
                for i, filiere in enumerate(filieres, 1)
            )
            + "\n\nSource : https://emsi.ma/"
        )

    # Villes et campus
    if any(word in text for word in [
        "quelles villes",
        "quels campus",
        "villes disponibles",
        "ou se trouve",
        "ou est situee"
    ]):

        villes = KNOWLEDGE_BASE["villes"]

        return (
            "L'EMSI est présente dans les villes suivantes :\n\n"
            + "\n".join("- " + ville for ville in villes)
            + "\n\nSource : https://emsi.ma/contact/"
        )

    # Horaires
    if "horaire" in text or "emploi du temps" in text:

        return (
            "Je ne dispose pas des horaires exacts de "
            "votre campus.\n\n"
            "Pour obtenir votre emploi du temps ou les "
            "horaires administratifs, veuillez contacter "
            "votre administration.\n\n"
            "https://emsi.ma/contact/"
        )

    # Aucune réponse trouvée
    return None


# ==========================================
# TEST DE LA BASE
# ==========================================

if __name__ == "__main__":

    while True:

        question = input("\nQuestion : ")

        if question.lower() == "exit":
            break

        answer = search_knowledge(question)

        if answer:
            print("\nRéponse :", answer)
        else:
            print("\nAucune information trouvée.")