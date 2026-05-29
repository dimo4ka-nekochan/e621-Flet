from .Services.login import logining
from .Services.posts import Posts
from .Services.tags import Tags
from .Services.favorites import Favorites

import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s:%(name)s:%(message)s"
)


class Client:
    def __init__(self):
        self.posts = Posts()
        self.tags = Tags()
        self.favorites = Favorites()

    def auth(self, login: str, api_key: str):
        logining(login, api_key)

