from enum import Enum
from copy import deepcopy


class Rating(Enum):
    SAFE = "s"
    QUESTIONABLE = "q"
    EXPLICIT = "e"


class Order(Enum):
    SCORE = "score"
    FAVORITES = "favcount"
    RANDOM = "random"
    NEWEST = "id"


class ContentType(Enum):
    IMAGE = (
        "filetype:png",
        "filetype:jpg",
    )

    ANIMATION = (
        "filetype:gif",
    )

    VIDEO = (
        "filetype:webm",
    )

    ANY = ()


class _Tags:
    def __init__(self):
        self._include: set[str] = set()
        self._exclude: set[str] = set()

    def add(self, *tags: str):
        self._include.update(tags)
        self._exclude.difference_update(tags)

    def exclude(self, *tags: str):
        self._exclude.update(tags)
        self._include.difference_update(tags)

    def clear(self):
        self._include.clear()
        self._exclude.clear()

    def remove(self, *tags: str):
        self._include.difference_update(tags)
        self._exclude.difference_update(tags)

    def build(self) -> list[str]:
        return [
            *sorted(self._include),
            *[f"-{tag}" for tag in sorted(self._exclude)]
        ]


class _MetaTag:
    def __init__(self, name: str):
        self.name = name
        self.value = None

    def __gt__(self, value):
        self.value = f">{value}"
        return self

    def __ge__(self, value):
        self.value = f">={value}"
        return self

    def __lt__(self, value):
        self.value = f"<{value}"
        return self

    def __le__(self, value):
        self.value = f"<={value}"
        return self

    def __eq__(self, value):
        self.value = value
        return self

    def clear(self):
        self.value = None

    def build(self):
        if self.value is None:
            return None

        return f"{self.name}:{self.value}"

    def __bool__(self):
        raise RuntimeError(
            f"{self.name} is a query filter and cannot be used as bool"
        )


class Query:
    """
    Конструктор поисковых запросов e621.

    Позволяет строить запросы через объектную модель,
    не используя напрямую синтаксис метатегов e621.

    Пример:

        query = Query()

        query.tags.add(
            "wolf",
            "cute"
        )

        query.tags.exclude(
            "gore"
        )

        query.score > 100
        query.favorites > 500

        query.rating = Rating.SAFE
        query.content_type = ContentType.IMAGE

        params = query.build()

    Результат:

        wolf cute
        -gore
        score:>100
        favcount:>500
        rating:s
        (filetype:png ~ filetype:jpg)

    Основные свойства:

        tags
            Управление обычными тегами.

        score
            Фильтр по рейтингу поста.

        favorites
            Фильтр по количеству избранных.

        ratio
            Фильтр по соотношению сторон.

        width
            Фильтр по ширине изображения.

        height
            Фильтр по высоте изображения.

        rating
            Ограничение по рейтингу контента.

        content_type
            Тип контента:
                IMAGE
                ANIMATION
                VIDEO

        order
            Сортировка результатов.

        favorited_by
            Поиск постов из избранного пользователя.

        page
            Номер страницы.

        limit
            Количество результатов.
    """
        
    def __init__(self):
        self.tags = _Tags()

        self.score = _MetaTag("score")
        self.favorites = _MetaTag("favcount")
        self.ratio = _MetaTag("ratio")
        self.width = _MetaTag("width")
        self.height = _MetaTag("height")

        self.rating: Rating | None = None
        self.order: Order | None = None
        self.content_type: ContentType | None = None
        self.favorited_by: str | None = None

        self.page = ""
        self.limit = 320

        self._meta: dict[str, str] = {}

    def meta(self, name: str, value):
        """
        Добавляет произвольный метатег e621.

        Используй этот метод, если нужный фильтр ещё не имеет
        отдельного свойства в Query.

        Примеры:

            query.meta("status", "deleted")
            # status:deleted

            query.meta("user", "SomeUser")
            # user:SomeUser

            query.meta("source", "twitter.com")
            # source:twitter.com

            query.meta("pool", 1234)
            # pool:1234

            query.meta("set", 5678)
            # set:5678

            query.meta("id", ">100000")
            # id:>100000

            query.meta("age", "<7d")
            # age:<7d

            query.meta("commenter", "SomeUser")
            # commenter:SomeUser

            query.meta("status", "any")
            # status:any

        Аргументы:
            name:
                Имя метатега без двоеточия.

                Например:
                    score
                    age
                    source
                    user
                    status

            value:
                Значение метатега.

                Может быть:
                    str
                    int
                    float
                    bool

        Примечание:
            Метод не проверяет корректность метатега.
            Ответственность за правильность имени и значения
            лежит на вызывающем коде.

            Это позволяет использовать любые существующие и
            будущие метатеги e621 без обновления библиотеки.
        """

        self._meta[name] = str(value)

    def copy(self):
        return deepcopy(self)

    def build(self):
        tags = []

        tags.extend(self.tags.build())

        for field in (
            self.score,
            self.favorites,
            self.ratio,
            self.width,
            self.height,
        ):
            value = field.build()
            if value:
                tags.append(value)

        if self.rating:
            tags.append(f"rating:{self.rating.value}")

        if self.order:
            tags.append(f"order:{self.order.value}")

        if self.content_type:
            content = self.content_type.value

            if len(content) == 1:
                tags.append(content[0])
            else:
                tags.append(
                    "(" + " ~ ".join(content) + ")"
                )

        if self.favorited_by:
            tags.append(f"fav:{self.favorited_by}")

        for key, value in self._meta.items():
            tags.append(f"{key}:{value}")

        return {
            "tags": " ".join(tags),
            "page": self.page,
            "limit": self.limit,
        }