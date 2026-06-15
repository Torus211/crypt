from flask import Flask, request, jsonify, render_template_string
from crypto_utils import xor_crypt, unpack_from_7bit

app = Flask(__name__)
SECRET_KEY = "my_secure_key"

storage = {"last_decrypted_message": "Пока сообщений нет. Отправьте что-нибудь с Узла А."}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Узел B - Приёмник</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #eef9f0; }
        .container { max-width: 600px; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        button { padding: 10px 20px; background: #28a745; color: white; border: none; border-radius: 4px; cursor: pointer; margin-bottom: 20px;}
        button:hover { background: #218838; }
        .message-box { padding: 15px; border: 2px dashed #28a745; background: #f8fff9; font-size: 18px; border-radius: 4px; word-wrap: break-word;}
    </style>
</head>
<body>
    <div class="container">
        <h2>Узел B (Приёмник)</h2>
        <p>Здесь отображаются расшифрованные данные, полученные от Узла А.</p>
        
        <button onclick="fetchData()">Проверить новые сообщения</button>
        
        <h3>Последнее расшифрованное сообщение:</h3>
        <div class="message-box" id="messageOutput">Загрузка...</div>
    </div>

    <script>
        async function fetchData() {
            const output = document.getElementById('messageOutput');
            output.innerText = "Получение данных...";
            
            try {
                const response = await fetch('/getdata');
                const data = await response.json();
                if (data.decrypted_message) {
                    output.innerText = data.decrypted_message;
                } else {
                    output.innerText = JSON.stringify(data);
                }
            } catch (error) {
                output.innerText = "Ошибка: " + error;
            }
        }
        
        window.onload = fetchData;
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/senddata', methods=['POST'])
def senddata():
    data = request.json
    ciphertext = data.get("ciphertext", [])
    original_length = data.get("original_length", 0)
    
    if not ciphertext:
        return jsonify({"error": "No ciphertext provided"}), 400

    unpacked_bytes = unpack_from_7bit(ciphertext, original_length)
    decrypted_bytes = xor_crypt(unpacked_bytes, SECRET_KEY)
    
    storage["last_decrypted_message"] = decrypted_bytes.decode('utf-8', errors='replace')
    
    return jsonify({"status": "Success. 7-bit unpacked and XOR decrypted."})

@app.route('/getdata', methods=['GET'])
def getdata():
    return jsonify({"decrypted_message": storage["last_decrypted_message"]})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)