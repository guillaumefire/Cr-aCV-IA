from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)

MODEL_NAME = "models/gemini-flash-lite-latest"


def get_api_key_from_request():
    data = request.get_json(silent=True) or {}
    api_key = (
        request.headers.get("X-Gemini-Api-Key")
        or data.get("gemini_api_key")
        or ""
    ).strip()
    return api_key


def get_client_for_request():
    api_key = get_api_key_from_request()
    if not api_key:
        return None, "Clé API Gemini manquante. Ajoute ta clé dans les paramètres du site."
    return genai.Client(api_key=api_key), None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate-cv", methods=["POST"])
def generate_cv():
    try:
        client, key_error = get_client_for_request()
        if key_error:
            return jsonify({"error": key_error}), 401

        data = request.get_json() or {}

        recherche = data.get("recherche", "")
        texte_vocal = data.get("texte_vocal", "")

        prompt = f"""
Tu es un expert en création de CV professionnels en français.

L'utilisateur recherche : {recherche}

Texte dicté par l'utilisateur :
{texte_vocal}

Crée un CV professionnel complet et clair.

Le CV doit contenir :
- Nom
- Contact
- Objectif professionnel
- Profil
- Expériences professionnelles
- Compétences
- Formation
- Langues
- Centres d'intérêt

Si une information manque, écris : À compléter.
Corrige les fautes et organise les informations.
Mets bien en avant que l'utilisateur recherche : {recherche}.
"""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        return jsonify({"cv": response.text})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/transform-cv", methods=["POST"])
def transform_cv():
    try:
        client, key_error = get_client_for_request()
        if key_error:
            return jsonify({"error": key_error}), 401

        data = request.get_json() or {}

        cv = data.get("cv", "")
        style = data.get("style", "moderne")

        prompt = f"""
Transforme ce CV en HTML professionnel.

Style demandé : {style}

CV original :
{cv}

Consignes :
- Retourne uniquement du HTML.
- Ne mets pas ```html.
- Le HTML doit être directement insérable dans une div.
- Toutes les zones de texte doivent être modifiables avec contenteditable="true".
- Utilise du CSS directement dans les balises avec style="".
- Fais une vraie mise en page de CV, pas juste du texte.
- Le CV doit être beau, lisible et professionnel.
- Sections obligatoires : contact, profil, expériences, compétences, formation, langues, centres d'intérêt.
"""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        html = response.text.replace("```html", "").replace("```", "")

        return jsonify({"html": html})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
