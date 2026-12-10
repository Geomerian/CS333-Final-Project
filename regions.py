from sqlmodel import Field, SQLModel

class Regions(SQLModel, table=True):
    location: str = Field(primary_key=True)
    biome: str