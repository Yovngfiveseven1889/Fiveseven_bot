import os
import requests
import time

TOKEN = os.environ["TOKEN"]
URL = f"https://api.telegram.org/bot{TOKEN}"
offset = 0
print("Bot prendido...")

while True:
    try:
        r = requests.get(f"{URL}/getUpdates", params={"offset": offset, "timeout": 30}).json()
        for update in r.get("result", []):
            offset = update["update_id"] + 1
            msg = update.get("message", {})
            texto = msg.get("text", "")
            chat_id = msg.get("chat", {}).get("id")
            if not chat_id:
                continue
            if texto == "/start":
                respuesta = "Hola! soy fiveseven usa /comandos para aprender a usar el bot y sus funciones"
            elif texto == "/ayuda":
                respuesta = "Comandos: /start /ayuda /hola"
            elif texto == "/hola":
                respuesta = "Holaaa, todo bien?"
            else:
                respuesta = f"Me dijiste: {texto}"
            requests.post(f"{URL}/sendMessage", json={"chat_id": chat_id, "text": respuesta})
    except Exception as e:
        print(e)
        time.sleep(5)
