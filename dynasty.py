from sqlmodel import Field, SQLModel

class Dynasty(SQLModel, table=True):
    name: str | None = Field(default=None, primary_key=True)
    founded: str | None

    