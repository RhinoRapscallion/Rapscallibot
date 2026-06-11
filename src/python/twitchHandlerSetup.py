from twitchHandler import TwitchHandler
import socketio

def print_message(chatter_id, chatter_name, fragments, cpcrid):
        print(chatter_id, chatter_name, fragments, cpcrid)

def twith_handler_setup(token, th: twitchHandler):
    th.set_token(token)
    sio = socketio.SimpleClient()
    sio.connect("http://localhost:5000")

    th.register_event("channel.chat.message", {"broadcaster_user_id": th.user_id, "user_id": th.user_id})
    th.register_event("channel.chat.notification", {"broadcaster_user_id": th.user_id,"user_id": th.user_id })
    th.register_event("channel.channel_points_custom_reward_redemption.add", { "broadcaster_user_id": th.user_id })
    

    @th.set_callback("channel.chat.message")
    def chatmsg(payload):
        print(payload["event"])
        message_id = payload['event']['message_id']
        message_type = payload['event']['message_type']
        chatter_id = payload["event"]['chatter_user_id']
        chatter_name = payload["event"]['chatter_user_name']
        message_fragments = payload["event"]['message']['fragments']
        badges = payload["event"]["badges"]
        
        color = payload["event"]["color"]
        if color == "":
            th.get_user_color(chatter_id)
        
        user = payload['event']['chatter_user_name']
        message = payload["event"]['message']['text']

        obj = {
            "message_id": message_id,
            "user": chatter_name,
            "fragments": [{
                    "type": x['type'],
                    "text": x['text'],
                    "emote": th.emotes.get_emote_url(x['emote']['id'], x['emote']['emote_set_id']) if x['emote'] else ""
                } for x in message_fragments],
            "badges": [th.emotes.get_badge_url(x["set_id"], x["id"]) for x in badges],
            "color": color,
            "highlighted": True if message_type == "channel_points_highlighted" else False
        }
        
        sio.emit('message_html', obj)
        return 0
    
    @th.set_callback('session_keepalive')
    def keepalive(message):
        return 0

    @th.set_callback("channel.chat.notification")
    def chatnotif(message):
        return 0
    
    @th.set_callback("channel.channel_points_custom_reward_redemption.add")
    def redemtion(payload):
        print(payload['event'])
        match payload["event"]['reward']["title"]:
            case "Hey Cro":
                th.send_chat_message(f"@{payload["event"]["user_name"]} Hey Cro")
    
    #th.send_chat_message("Rapscallibot Connected")

