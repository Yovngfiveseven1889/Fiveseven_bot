import os
import requests
import time
import sqlite3

TOKEN = os.environ["TOKEN"]
URL = f"https://api.telegram.org/bot{TOKEN}"
offset = 0
print("Bot prendido...")

conn = sqlite3.connect("bot.db")
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY, nombre TEXT)")
conn.commit()

try:
    cur.execute("ALTER TABLE usuarios ADD COLUMN tokens INTEGER DEFAULT 0")
    conn.commit()
except:
    pass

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
            nombre = msg.get("from", {}).get("first_name", "")
            cur.execute("INSERT OR IGNORE INTO usuarios (id, nombre) VALUES (?, ?)", (chat_id, nombre))
            conn.commit()
            if texto == "/start":
                respuesta = "Hola! soy fiveseven usa /comandos para aprender a usar el bot y sus funciones"
            elif texto == "/ayuda":

                respuesta = "Comandos: /start /ayuda /hola /menu"
            elif texto == "/hola":
                respuesta = "Holaaa, todo bien?"
            elif texto == "/menu":
                    respuesta = (
                        "📋 PANEL DE COMANDOS\n\n"
                        "🔎 BÚSQUEDAS GENERALES\n"
                        "/dni\n"
                        "/cuit\n"
                        "/email\n\n"
                        "🚗 AUTOMOTORES\n"
                        "/vehiculo\n\n"
                        "👤 CUENTA\n"
                        "/saldo\n"
                        "/id\n"
                        "/ayuda"
                    )
            elif texto == "/id":
                respuesta = f"Tu ID es: {chat_id}"
            elif texto.startswith("/dar"):
                if chat_id != 8835786925:
                    respuesta = "Solo el dueño puede dar tokens"
                else:
                    try:
                        partes = texto.split()
                        destino = int(partes[1])
                        cantidad = int(partes[2])
                        cur.execute("UPDATE usuarios SET tokens = tokens + ? WHERE id = ?", (cantidad, destino))
                        conn.commit()
                        respuesta = f"Le diste {cantidad} tokens a {destino}"
                    except:
                        respuesta = "Usá así: /dar ID CANTIDAD"
            elif texto == "/saldo":
                cur.execute("SELECT tokens FROM usuarios WHERE id = ?", (chat_id,))
                fila = cur.fetchone()
                respuesta = f"Tenés {fila[0] if fila else 0} tokens"
            else:
                respuesta = f"Me dijiste: {texto}"
            requests.post(f"{URL}/sendMessage", json={"chat_id": chat_id, "text": respuesta})
    except Exception as e:
        print(e)
        time.sleep(5)
