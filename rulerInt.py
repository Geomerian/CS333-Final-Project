from sqlmodel import Field, SQLModel
from sqlmodel import ForeignKeyConstraint

class RulerInt(SQLModel, table=True):
    nations: str = Field(primary_key=True, foreign_key="nation.name")
    rulers: str = Field(primary_key=True)
    reigns: str = Field(primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(
            ["rulers", "reigns"],  
            ["ruler.name", "ruler.reign"],
        ),
    )