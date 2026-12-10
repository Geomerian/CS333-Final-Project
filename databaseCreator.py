from sqlmodel import Field, SQLModel, Session, create_engine, select
import csv
from dynasty import Dynasty
from era import Era
from flashcard import Flashcard
from nation import Nation
from regions import Regions
from regionsInt import RegionsInt
from ruler import Ruler
from rulerInt import RulerInt
import os

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
def get_or_create(session, model, **kwargs):
    
    pks = [
        name
        for name, field in model.model_fields.items()
        if getattr(field, "primary_key", False)
    ]

    pk_kwargs = {k: kwargs[k] for k in pks}

    stmt = select(model).where(*(getattr(model, key) == value for key, value in pk_kwargs.items()))
    result = session.exec(stmt).first()

    if result:
        return result

    obj = model(**kwargs)
    session.add(obj)
    session.commit()
    session.refresh(obj)
    return obj

def loadDatabase(csv_path = "database.csv"):

    #Loads in database
    with Session(engine) as session, open(csv_path, newline="") as csvfile:
        reader = csv.DictReader(csvfile)

        for row in reader:

            #Insert Nation
            nation = get_or_create(session, Nation, name = row["Nation"], longevity = row["Nation Longevity"])
            
            #Insert Dynasty
            dynasty = None
            
            if row["Dynasty"]:
                dynasty = get_or_create(session, Dynasty, name = row["Dynasty"], founded = row["Dynasty Founded"])
                
            #Insert Era
            era = get_or_create(session, Era, eraName = row["Era"], eraRange = row["Era Range"])
            
            #Insert Ruler
            ruler = get_or_create(session, Ruler, name = row["Ruler"], reign = row["Reign"], title = row["Title"], dynasty = dynasty.name if dynasty else None, era = era.eraName)
            get_or_create(session, RulerInt, rulers = ruler.name, reigns = ruler.reign, nations = nation.name)
            
            #Insert Regions
            region = get_or_create(session, Regions, location=row["Regions"], biome=row["Biome"])
            get_or_create(session, RegionsInt, rulers = ruler.name, reigns = ruler.reign, location = region.location)