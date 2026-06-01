from .Services.login import logining
from .Services.posts import Posts
from .Services.tags import Tags
from .Services.favorites import Favorites
from .params import Query

import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s:%(name)s:%(message)s"
)
logger = logging.getLogger("CLIENT")


class Client:
    mental_health_mode_tags = [
        "hyper_belly",
        "overweight",
        "squirming",
        "hyper_breasts",
        "hyper_butt",
        "hyper_thighs",
        "cock_vore",
        "feces",
        "armpit_sniffing",
        "fart",
        "inflation",
        "infestation"
    ]

    def __init__(self):
        self.query = Query()
        self.mental_health_mode  = True

        self.posts = Posts(self.query)
        self.tags = Tags()
        self.favorites = Favorites()

    def auth(self, login: str, api_key: str):
        logining(login, api_key)

    @property
    def mental_health_mode (self):
        return self._safe_mode

    @mental_health_mode .setter
    def mental_health_mode (self, value: bool):
        self._safe_mode = value

        if value:
            self.query.tags.exclude(*self.mental_health_mode_tags)
            logger.info("Sanity preserved")
        else:
            self.query.tags.remove(*self.mental_health_mode_tags)
            logger.warning("Abandoning sanity...")