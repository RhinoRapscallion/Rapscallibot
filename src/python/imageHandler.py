import requests

class EmoteHandler:
    def __init__(self, headers, user_id):
        self.headers = headers
        self.known_urls = {}
        self.sets = {}
        self.badges = {}

        resp = requests.get(f'https://api.twitch.tv/helix/chat/emotes/set?emote_set_id=0', headers=self.headers)
        if resp.status_code != 200:
            print("Error Loading Emotes")
            raise(ValueError)

        self.sets["0"] = json.loads(resp.content)

        resp = requests.get(f'https://api.twitch.tv/helix/chat/badges/global', headers=self.headers)
        if resp.status_code != 200:
            print("Error Loading Badges")
            raise(ValueError)

        for badge_set in json.loads(resp.content)['data']:
            set_id = badge_set['set_id']
            self.badges[set_id] = {}
            for version in badge_set["versions"]:
                self.badges[set_id][version['id']] = version['image_url_4x']

        resp = requests.get(f'https://api.twitch.tv/helix/chat/badges?broadcaster_id={user_id}', headers=self.headers)
        if resp.status_code != 200:
            print("Error Loading Badges")
            raise(ValueError)

        for badge_set in json.loads(resp.content)['data']:
            set_id = badge_set['set_id']
            self.badges[set_id] = {}
            for version in badge_set["versions"]:
                self.badges[set_id][version['id']] = version['image_url_4x']
        
        for key in self.badges:
            print(key)
            for badge in self.badges[key]:
                print(badge, self.badges[key][badge])

    def get_badge_url(self, badge_set, badge_id):
        return self.badges.get(badge_set, None).get(badge_id, None)
        
    def get_set(self, set_id):
        e_set = self.sets.get(set_id, None)
        if e_set: return e_set

        resp = requests.get(f'https://api.twitch.tv/helix/chat/emotes/set?emote_set_id={set_id}', headers=self.headers)
        if resp.status_code != 200:
            print("emoteError")
            return None

        self.sets[str(set_id)] = json.loads(resp.content)
        return self.get_set(set_id)
    
    def get_emote_url(self, e_id, set_id):
        url = self.known_urls.get(set_id+"-"+e_id, None)
        if url: return url

        emotes = self.get_set(set_id)
        if not emotes: return None

        found = [e for e in emotes['data'] if e['id'] == e_id]

        if len(found) < 1:
            return None
        
        emote = found[0]

        emote_id = emote['id']
        emote_format = "animated" if "animated" in emote['format'] else "static"
        emote_scale = "3.0" if '3.0' in emote['scale'] else "2.0" if '2.0' in emote['scale'] else "1.0"
        emote_theme_mode = 'dark' if 'dark' in emote['theme_mode'] else 'light'

        url = emotes['template'].replace('{{id}}', emote_id).replace('{{format}}', emote_format).replace('{{theme_mode}}', emote_theme_mode).replace('{{scale}}', emote_scale)
        self.known_urls[set_id+"-"+emote_id] = url
        return url