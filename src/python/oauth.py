class OAuth:
    def __init__(self, client_id, client_secret):
        self.id = client_id
        self.secret = secret
    
    def get_oauth_url(self):
        scope_str = ""
        for count, scope in enumerate(self.scopes, start=1):
            scope_str += scope
            if count < len(self.scopes): scope_str += "+"

        url = "https://id.twitch.tv/oauth2/authorize?response_type=code"
        url += f"&{self.client_id}"
        url += f"&redirect_uri=http://localhost:5000/"
        url += f"&scope={scope_str}"