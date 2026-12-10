from sqlmodel import Field, SQLModel

class Nation(SQLModel, table=True):
    name: str = Field(primary_key=True)
    longevity: str