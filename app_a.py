from flask import Flask, request, jsonify, render_template_string
import requests
from crypto_utils import xor_crypt, pack_to_7bit

app = Flask(__name__)
SECRET_KEY = "my_secure_key"
CONTAINER_B_URL = "http://container_b:5000/senddata"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Узел А - Отправитель</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f4f4f9; }
        .container { max-width: 600px; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        textarea { width: 100%; height: 100px; margin-bottom: 10px; padding: 10px; box-sizing: border-box; }
        button { padding: 10px 20px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; }
        button:hover { background: #0056b3; }
        pre { background: #333; color: #0f0; padding: 15px; border-radius: 4px; overflow-x: auto; white-space: pre-wrap; }
    </style>
</head>
<body>
    <div class="container">
        <h2>Узел А (Отправитель)</h2>
        <p>Введите сообщение для шифрования (XOR) и упаковки (7-bit):</p>
        <textarea id="messageInput">16. Polkadot (Parachains) — мультицепочечная архитектура...</textarea>
        <button onclick="sendMessage()">Зашифровать и Отправить</button>
        
        <h3>Лог работы протокола:</h3>
        <pre id="logOutput">Ожидание действий...</pre>
    </div>

    <script>
        async function sendMessage() {
            const msg = document.getElementById('messageInput').value;
            const log = document.getElementById('logOutput');
            
            // ЖЕЛЕЗОБЕТОННЫЙ ВАРИАНТ: без спецсимволов переноса строки
            log.innerText = "Шифрование и отправка... ";
            
            try {
                const response = await fetch('/send_message', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: msg })
                });
                const data = await response.json();
                log.innerText += JSON.stringify(data, null, 2);
            } catch (error) {
                log.innerText += "Ошибка: " + error;
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/send_message', methods=['POST'])
def send_message():
    data = request.json
    message = data.get("message", "")
    
    encrypted_bytes = xor_crypt(message.encode('utf-8'), SECRET_KEY)
    packed_data = pack_to_7bit(encrypted_bytes)
    
    payload = {
        "ciphertext": packed_data,
        "original_length": len(encrypted_bytes)
    }
    
    try:
        response = requests.post(CONTAINER_B_URL, json=payload)
        return jsonify({
            "step_1": "Message encrypted (XOR)",
            "step_2": "Ciphertext packed to 7-bit",
            "packed_payload": packed_data,
            "response_from_node_b": response.json()
        })
    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)