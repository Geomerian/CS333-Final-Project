from sqlmodel import Field, SQLModel

class Era(SQLModel, table=True):
    eraName: str = Field(primary_key=True)
    eraRange: str