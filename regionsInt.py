from sqlmodel import Field, SQLModel
from sqlmodel import ForeignKeyConstraint

class RegionsInt(SQLModel, table=True):
    location: str = Field(primary_key=True, foreign_key="regions.location")
    rulers: str = Field(primary_key=True)
    reigns: str = Field(primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(
            ["rulers", "reigns"],
            ["ruler.name", "ruler.reign"],
        ),
    )