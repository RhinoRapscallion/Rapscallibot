from flask import Flask
from flask import Response
from flask_socketio import SocketIO, send, emit

import requests
import json

import threading

from twitchHandler import *
import twitchHandlerSetup

from secrets import *
import time

app = Flask("app")
socketio = SocketIO()

token = None

th = TwitchHandler(client_id, client_secret)

scopes = [
    "channel:send:chat",
    "channel:read:chat",
]

@app.route("/chat-overlay.css")
def chat_overlay_stylesheet():
    with open("src/css/chat-overlay.css", "rb") as f:
        return Response(f.read(), headers={"Content-Type": "text/css"})

@app.route("/chat-overlay.js")
def chat_overlay_script():
    with open("src/javascript/chat-overlay.js", "rb") as f:
        return Response(f.read(), headers={"Content-Type": "text/javascript"})

@app.route("/chat-overlay")
def chat_overlay_html():
    with open("src/html/chat-overlay.htm", "rb") as f:
        return Response(f.read())

@app.get("/config")
@app.get("/")
def config_page():
    with open("src/html/config.htm", "rb") as f:
        return Response(f.read())

@app.get("/config.css")
def config_stylesheet():
    with open("src/css/config.css", "rb") as f:
        return Response(f.read(), headers={"Content-Type": "text/css"})

@app.get("/config.js")
def auth_page():
    with open("src/js/config.js", "rb") as f:
        return Response(f.read(), headers={"Content-Type": "text/css"})

@app.post("/auth")
def auth_get():
    pass

@socketio.on('message_html')
def message_html(message):
    emit('overlay_chat_msg', message, broadcast=True)

if __name__=="__main__":
    try:
        token = None
        try:
            with open("token.txt", 'r') as token_fd:
                token = token_fd.readline().rstrip()
        except FileNotFoundError:
            print("token.txt not found")
            exit()

        resp = requests.get('https://id.twitch.tv/oauth2/validate', headers={'Authorization': f'OAuth {token}'})

        if resp.status_code == 200:
            js = json.loads(resp.content.decode())
            userid = js.get("user_id", None)
            if userid == None:
                print("Invalid UserID")
                exit()
        else:
            print("Token Invalid")
            exit()
        
        socketio.init_app(app)

        flask_thread = threading.Thread(target=socketio.run, args=[app], kwargs={"port": 5000}, daemon=True)
        flask_thread.start()

        time.sleep(2)

        twitchHandlerSetup.twith_handler_setup(token, th)

        twitch_handler_thread = threading.Thread(target=th.start_websocket, daemon=True)
        twitch_handler_thread.start()

        flask_thread.join()
        twitch_handler_thread.join()

    except KeyboardInterrupt:
        quit()