from dataclasses import dataclass


class Endpoint:
    def __init__(self, name):
        self.name = name

    def _option(self, p):
        if p:
            return "/" + p + ".json"
        return ".json"

    def __call__(self, option=None):
        return Endpoints.BASE + "/" + self.name + self._option(option)  


@dataclass(frozen=True)
class Endpoints:
    BASE: str = "https://e621.net"

    posts = Endpoint("posts")
    tags = Endpoint("tags")
    wiki_pages = Endpoint("wiki_pages")
    favorites = Endpoint("favorites")
    pools = Endpoint("pools")
    post_sets = Endpoint("post_sets")
    comments = Endpoint("comments")
    artists = Endpoint("artists")
    users = Endpoint("users")
    popular = Endpoint("popular")
    counts = Endpoint("counts")
    notes = Endpoint("notes")
    post_flags = Endpoint("post_flags")
    uploads = Endpoint("uploads")
    forum_topics = Endpoint("forum_topics")
    dmails = Endpoint("dmails")
    blips = Endpoint("blips")   