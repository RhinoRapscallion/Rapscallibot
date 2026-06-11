from websockets.sync.client import connect
import json
import requests
import colorsys
from random import random
import re
from imageHandler import EmoteHandler

class TwitchHandler:
    def __init__(self, client_id, client_secret):
        self.eventCallbacks = {}
        self.registered_events = {}
        self.token = None
        self.user_id = ""
        self.headers = {}
        self.known_users = {}
        self.emotes = None
        self.scopes = []
        self.client_id = client_id
        self.secret = client_secret

    def set_token(self, token):
        if not self.validate_token(token):
            return False

        self.token = token

        self.headers={
            "Client-Id": self.client_id,
            "Authorization":f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

        self.emotes = EmoteHandler(self.headers, self.user_id)

        return True
    
    def validate_token(self, token):
        resp = requests.get('https://id.twitch.tv/oauth2/validate', headers={'Authorization': f'OAuth {token}'})

        if resp.status_code == 200:
            js = json.loads(resp.content.decode())
            self.user_id = js.get("user_id", None)
            if self.user_id == None:
                print("Invalid UserID")
                return False
        else:
            print("Invalid Token")
            return False
        
        return True
    
    def set_callback(self, event_name):
        def set_callback(function):
            self.eventCallbacks[event_name] = function
        return set_callback
    
    def call_event(self, event_type, message):
        callback_function = self.eventCallbacks.get(event_type, None)
        if callback_function: return callback_function(message)
        else:
            print("Missing Callback For:", event_type) 
            return -1
    
    def get_user_color(self, user_id):
        color = self.known_users.get(user_id, None)
        if not color:
            hue = random()
            r, g, b = colorsys.hsv_to_rgb(hue, 1, 1)
            color = "#{:0>2X}{:0>2X}{:0>2X}".format(int(r*255), int(g*255), int(b*255))
            self.known_users[user_id] = color
        
        return color
    
    def set_user_color(self, user_id, color):
        pat = re.compile(r"#([0-9a-fA-F]){6}")
        if re.fullmatch(pat, color):
            self.known_users[user_id] = color
            return 0
        else:
            print(f"invalid color: {color}")
            return -1
    
    def register_event(self, event_type, condition, scopes = None):
        self.registered_events[event_type] = {"type": event_type, "condition": condition}
        if scopes:
            for scope in scopes: self.scopes.append(scope)
    


    
    def send_chat_message(self, message, reply_msg_id = None):
        payload = {
            "broadcaster_id": self.user_id,
            "sender_id": self.user_id,
            "message": message
        }

        if reply_msg_id: payload["reply_parent_message_id"] = reply_msg_id

        requests.post("https://api.twitch.tv/helix/chat/messages", json=payload, headers=self.headers)
    
    def start_websocket(self):
        if not self.token:
            print("token not initilized")
            return -1

        print ("Connecting: ")
        with connect("wss://eventsub.wss.twitch.tv/ws") as websocket:
            welcome = json.loads(websocket.recv())

            session_id = welcome["payload"]["session"]["id"]

            print("registering Events")

            for event in self.registered_events:
                if self._api_event_registration(session_id, event, self.registered_events[event]['condition']) == 0:
                    print(f"succesfully registered {event}")
                else:
                    print("unsuccesful event registry")

            print("done")
            while True:
                try:
                    recv = websocket.recv()
                    meta = json.loads(recv)["metadata"]
                    message = json.loads(recv)["payload"]
                    try:
                        if meta["message_type"] == "session_keepalive":
                            self.call_event("session_keepalive", None)

                        elif meta["message_type"] == "notification":
                            print(message["subscription"]["type"])

                            try:
                                self.call_event(message["subscription"]["type"], message)
                            except Exception as e:
                                print(e)
                        
                    except KeyError:
                        print(f"Message Error: {meta} {message}")
                except KeyboardInterrupt:
                    break
        return 0

    def _api_event_registration(self, session_id, event_type, condition):
        msg = {
            "type": event_type,
            "version": "1",
            "condition": condition,
            "transport": {
                    "method": "websocket",
                    "session_id": session_id
            }
        }

        resp = requests.post("https://api.twitch.tv/helix/eventsub/subscriptions", json.dumps(msg), headers=self.headers)

        if not resp.status_code == 202:
            print("Unable to Subscribe: Error", resp.status_code, "\nResponse:", resp.content)
            return -1
        
        else:
            return 0