from sqlmodel import Field, SQLModel

class Flashcard(SQLModel, table=True):
    front: str | None = None
    back: str | None = None
    indexNum: int | None = Field(default=None, primary_key=True)