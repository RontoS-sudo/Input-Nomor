from flask import Flask, request, render_template_string, make_response
import base64
import os
import secrets
from datetime import datetime, timezone, timedelta

app = Flask(__name__)

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "solved_tokens.txt")
STATUS_KEY = os.environ.get("STATUS_KEY", "rontos123")

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head><title>Input Angka</title></head>
<body style="font-family: sans-serif; max-width: 400px; margin: 50px auto;">
    <h2>Input Angka (1 - 100)</h2>
    <p>Masukkan angka pada formulir di bawah ini.</p>

    <form id="guessForm" onsubmit="return validateAndSubmit(event)">
        <input type="number" id="angka" name="angka" min="1" max="100" required>
        <button type="submit">Kirim</button>
    </form>
    <p id="result" style="color: red; font-weight: bold;"></p>

    <script>
        function validateAndSubmit(e) {
            e.preventDefault();
            const val = parseInt(document.getElementById('angka').value);
            if (val < 1 || val > 100) {
                document.getElementById('result').innerText = "Angka harus berada di rentang 1 - 100.";
                return false;
            }

            fetch('/check', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({guess: val})
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById('result').innerText = data.message;
            });
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    resp = make_response(render_template_string(HTML_PAGE))
    encoded_state = base64.b64encode(b"tugas=calas").decode()
    resp.set_cookie('ui_state', encoded_state)
    return resp

@app.route('/check', methods=['POST'])
def check():
    data = request.get_json(silent=True) or {}
    guess = data.get('guess')

   
    if isinstance(guess, str) and guess.strip().lower() in {
        "dzulkifar dava fachreza",
        "dzulkifar",
        "dava",
        "fachreza",
    }:
        clean_name = guess.strip()
        token = str(secrets.randbelow(900000) + 100000)
        wib = timezone(timedelta(hours=7))
        timestamp = datetime.now(wib).strftime("%Y-%m-%d %H:%M:%S WIB")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{timestamp} | {clean_name} | {token}\n")
        return {"message": f"Berhasil, {clean_name}! Token kamu: {token}"}
    elif (isinstance(guess, int) and 1 <= guess <= 100) or isinstance(guess, str):
        return {"message": "Belum tepat."}
    else:
        return {"message": "Format tidak sesuai."}

@app.route('/status')
def status():
    if request.args.get('key') != STATUS_KEY:
        return "Akses ditolak.", 403
    if not os.path.exists(LOG_FILE):
        return "Belum ada yang berhasil.", 200, {"Content-Type": "text/plain; charset=utf-8"}
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        content = f.read().strip() or "Belum ada yang berhasil."
    return content, 200, {"Content-Type": "text/plain; charset=utf-8"}

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)