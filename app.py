"""
Apotek AI — Flask Web Server
Usage: python app.py
"""

from flask import Flask, request, jsonify, send_from_directory
from src.services.rag_service import generate_response

app = Flask(__name__, static_folder="starter", static_url_path="")


# ── Pages ────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the chatbot HTML page."""
    return send_from_directory("starter", "index.html")


# ── API ──────────────────────────────────────────────────

@app.route("/api/chat", methods=["POST"])
def chat():
    """Receive user message, run RAG pipeline, return AI response."""
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()

    if not message:
        return jsonify({"error": "Pesan tidak boleh kosong"}), 400

    try:
        reply = generate_response(message)
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"error": f"Terjadi kesalahan: {e!s}"}), 500


# ── Entry Point ──────────────────────────────────────────

if __name__ == "__main__":
    print("🚀 Server berjalan di http://localhost:5000")
    app.run(debug=True, port=5000)
