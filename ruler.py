from sqlmodel import Field, SQLModel

class Ruler(SQLModel, table=True):
    name: str = Field(primary_key=True)
    title: str
    reign: str = Field(primary_key=True)
    dynasty: str | None = Field(default=None, foreign_key="dynasty.name")
    era: str = Field(default=None, foreign_key="era.eraName")