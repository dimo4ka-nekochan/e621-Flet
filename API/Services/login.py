import logging
logger = logging.getLogger("Logining")


class Logining:
    def __init__(self):
        self.login: str
        self.api_key: str

        self.change_auth_credentials_subscribers = []

    def __call__(self, login: str, api_key: str):
        self.login = login
        self.api_key = api_key

        logger.info(f"Client authenticated as {self.login}")
        for subscriber in self.change_auth_credentials_subscribers:
            subscriber(login, api_key)

    def credentials(self):
        if not self.login or not self.api_key:
            return None
        
        return self.login, self.api_key
    

logining = Logining()