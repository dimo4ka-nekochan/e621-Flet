from datetime import datetime
from typing import Any

from pydantic import BaseModel


class Post(BaseModel):
    id: int
    created_at: datetime
    updated_at: datetime
    file: File
    preview: Preview
    sample: Sample
    score: Score
    tags: Tags
    flags: Flags
    relationships: Relationships
    locked_tags: list[str]
    change_seq: int
    rating: str
    fav_count: int
    sources: list[str]
    pools: list[int]
    approver_id: int | None
    uploader_id: int
    uploader_name: str
    description: str
    comment_count: int
    is_favorited: bool
    has_notes: bool
    duration: float | None


    class File(BaseModel):
        width: int
        height: int
        ext: str
        size: int
        md5: str
        url: str | None


    class Preview(BaseModel):
        width: int
        height: int
        url: str | None
        alt: str | None


    class Alternate(BaseModel):
        type: str
        height: int
        width: int
        urls: list[str]


    class Sample(BaseModel):
        has: bool
        height: int
        width: int
        url: str | None
        alt: str | None
        alternates: dict[str, Any]


    class Score(BaseModel):
        up: int
        down: int
        total: int


    class Tags(BaseModel):
        general: list[str]
        artist: list[str]
        contributor: list[str]
        copyright: list[str]
        character: list[str]
        species: list[str]
        invalid: list[str]
        meta: list[str]
        lore: list[str]


    class Flags(BaseModel):
        pending: bool
        flagged: bool
        note_locked: bool
        status_locked: bool
        rating_locked: bool
        deleted: bool


    class Relationships(BaseModel):
        parent_id: int | None
        has_children: bool
        has_active_children: bool
        children: list[int]


class Tag(BaseModel):
    id: int
    name: str
    post_count: int
    category: int
    is_locked: bool
    created_at: str
    updated_at: str