from typing import Any


class MetaTegStr:
    def __init__(self, name: str):
        self.name = name

    def __call__(self, value: Any):
        return f"{self.name}:{value}"
    
    def __eq__(self, value: Any):
        return f"{self.name}:{value}"

    def __ne__(self, value: Any):
        return f"-{self.name}:{value}"


class MetaTagInt(MetaTegStr):
    def __gt__(self, value: Any):
        return f"{self.name}:>{value}"

    def __lt__(self, value: Any):
        return f"{self.name}:<{value}"

    def __ge__(self, value: Any):
        return f"{self.name}:>={value}"

    def __le__(self, value: Any):
        return f"{self.name}:<={value}"

    
class PostParams(dict):
    def __init__(self, limit: int = 320, page: str = ""):
        super().__init__()
        
        self.limit = limit
        self.page = page
        self.tags = self.TagsBuilder()

    def items(self):
        yield "limit", self.limit

        if self.page:
            yield "page", self.page

        if str(self.tags):
            yield "tags", str(self.tags)

    def keys(self):
        for key, _ in self.items():
            yield key

    def __getitem__(self, key):
        return dict(self.items())[key]

    def __iter__(self):
        return self.keys()

    def __len__(self):
        return len(tuple(self.items()))

    class TagsBuilder:
        def __init__(self):
            self.tags: list[str] = []

        def add(self, *values):
            self.tags.extend(
                str(value)
                for value in values
            )

            return self

        def __str__(self):
            return " ".join(self.tags)


class Tags:
    rating = MetaTegStr("rating")
    order = MetaTegStr("order")
    score = MetaTegStr("score")
    pool = MetaTagInt("pool")

    class File:
        width = MetaTagInt("width")
        height = MetaTagInt("height")
        typy = MetaTegStr("type")
        filesize = MetaTagInt("filesize")
        duration = MetaTagInt("duration")

    class User:
        user_id = MetaTegStr("user_id")
        user = MetaTegStr("user")
        fav = MetaTegStr("fav")
        voted = MetaTegStr("voted")  
