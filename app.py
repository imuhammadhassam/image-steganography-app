"""
StegoVault - Image Steganography Backend
=========================================
Run:  python app.py
API available at http://localhost:5000
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from PIL import Image
import numpy as np
import base64, io, os

app = Flask(__name__, static_folder=".")
CORS(app)

# ── Serve frontend ──────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(".", "index.html")

# ── Helpers ─────────────────────────────────────────────────
def pil_to_b64(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()

def file_to_array(file_key):
    f = request.files[file_key]
    img = Image.open(f.stream).convert("RGB")
    return img, np.array(img, dtype=np.uint8)

# ── Hide Image ───────────────────────────────────────────────
@app.route("/hide", methods=["POST"])
def hide():
    try:
        cover_img, cover = file_to_array("cover")
        _, secret        = file_to_array("secret")
        bits             = int(request.form.get("bits", 4))

        # Resize secret to match cover
        if cover.shape != secret.shape:
            sec_pil = Image.fromarray(secret).resize(
                (cover.shape[1], cover.shape[0]), Image.LANCZOS)
            secret = np.array(sec_pil, dtype=np.uint8)

        keep       = 8 - bits
        mask       = np.uint8((0xFF << bits) & 0xFF)
        stego      = (cover & mask) | (secret >> keep).astype(np.uint8)

        # Quality metrics
        diff  = cover.astype(float) - stego.astype(float)
        mse   = float(np.mean(diff ** 2))
        psnr  = round(20 * np.log10(255 / np.sqrt(mse)), 2) if mse > 0 else 999
        rating = "Excellent" if psnr > 40 else "Good" if psnr > 30 else "Fair"

        stego_img = Image.fromarray(stego)
        return jsonify({
            "ok":     True,
            "image":  pil_to_b64(stego_img),
            "psnr":   psnr,
            "mse":    round(mse, 2),
            "rating": rating,
            "bits":   bits
        })
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400

# ── Reveal Image ─────────────────────────────────────────────
@app.route("/reveal", methods=["POST"])
def reveal():
    try:
        _, stego = file_to_array("stego")
        bits     = int(request.form.get("bits", 4))
        keep     = 8 - bits
        mask     = np.uint8((1 << bits) - 1)
        recovered = ((stego & mask) << keep).astype(np.uint8)

        return jsonify({
            "ok":    True,
            "image": pil_to_b64(Image.fromarray(recovered)),
            "bits":  bits
        })
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400

if __name__ == "__main__":
    print("\n╔══════════════════════════════════════╗")
    print("║  StegoVault running!                 ║")
    print("║  Open: http://localhost:5000          ║")
    print("╚══════════════════════════════════════╝\n")
    app.run(debug=True, port=5000)
