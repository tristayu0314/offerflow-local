"""Localhost API and web application."""
from __future__ import annotations

from flask import Flask, jsonify, render_template, request

from .db import connect
from .extraction import extract_candidates
from .extraction.documents import DocumentParseError, extract_text
from .offers import create_offer, list_offers, set_final_choice, update_acceptance, update_deposit
from .reminders import due_reminders

def create_app(database=None) -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config["DATABASE"] = database

    def db():
        return connect(app.config["DATABASE"])

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/extract")
    def extract():
        payload = request.get_json(silent=True) or {}
        try:
            return jsonify(extract_candidates(payload.get("text", "")))
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.post("/api/extract-file")
    def extract_file():
        uploaded = request.files.get("file")
        if uploaded is None or not uploaded.filename:
            return jsonify({"error": "Choose a PDF, DOCX, or TXT file."}), 400
        try:
            content = uploaded.read(15 * 1024 * 1024 + 1)
            text = extract_text(uploaded.filename, content)
            candidates = extract_candidates(text)
            candidates["source_filename"] = uploaded.filename
            candidates["source_retained"] = False
            return jsonify(candidates)
        except (DocumentParseError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.get("/api/offers")
    def offers():
        with db() as conn:
            return jsonify(list_offers(conn))

    @app.post("/api/offers")
    def save_offer():
        payload = request.get_json(silent=True) or {}
        if payload.get("review_confirmed") is not True:
            return jsonify({"error": "Review confirmation is required before saving."}), 400
        try:
            with db() as conn:
                offer = create_offer(
                    conn,
                    student_name=payload.get("student_name", ""),
                    university=payload.get("university", ""),
                    programme=payload.get("programme", ""),
                    accept_deadline=payload.get("accept_deadline") or None,
                    deposit_deadline=payload.get("deposit_deadline") or None,
                    notes=payload.get("notes", ""),
                )
            return jsonify(offer), 201
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.patch("/api/offers/<int:offer_id>/acceptance")
    def acceptance(offer_id):
        payload = request.get_json(silent=True) or {}
        try:
            with db() as conn:
                return jsonify(update_acceptance(conn, offer_id, payload.get("status", "")))
        except (ValueError, KeyError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.patch("/api/offers/<int:offer_id>/deposit")
    def deposit(offer_id):
        payload = request.get_json(silent=True) or {}
        try:
            with db() as conn:
                return jsonify(update_deposit(conn, offer_id, payload.get("status", "")))
        except (ValueError, KeyError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.patch("/api/offers/<int:offer_id>/final-choice")
    def final_choice(offer_id):
        payload = request.get_json(silent=True) or {}
        try:
            with db() as conn:
                return jsonify(set_final_choice(conn, offer_id, bool(payload.get("selected", True))))
        except KeyError as exc:
            return jsonify({"error": str(exc)}), 404

    @app.get("/api/reminders")
    def reminders():
        with db() as conn:
            return jsonify(due_reminders(list_offers(conn)))

    return app

def main():
    create_app().run(host="127.0.0.1", port=8765, debug=False)

if __name__ == "__main__":
    main()
