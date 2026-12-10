from sqlmodel import Session, select
import databaseCreator
from ruler import Ruler
from rulerInt import RulerInt
from nation import Nation

def rulerSearch(session: Session, name_query: str):
    stmt = (
        select(Ruler, RulerInt, Nation)
        .join(RulerInt, (Ruler.name == RulerInt.rulers) & (Ruler.reign == RulerInt.reigns))
        .join(Nation, Nation.name == RulerInt.nations)
        .where(Ruler.name.ilike(f"%{name_query}%"))
    )
    searchResults = session.exec(stmt).all()
    return searchResults

def nationSearch(session: Session, nation_query: str):
    stmt = (
        select(Ruler, RulerInt, Nation)
        .join(RulerInt, (Ruler.name == RulerInt.rulers) & (Ruler.reign == RulerInt.reigns))
        .join(Nation, Nation.name == RulerInt.nations)
        .where(Nation.name.ilike(f"%{nation_query}%"))
    )
    searchResults = session.exec(stmt).all()
    return searchResults

def reignSearch(session: Session, reign_query: str):
    stmt = (
        select(Ruler, RulerInt, Nation)
        .join(RulerInt, (Ruler.name == RulerInt.rulers) & (Ruler.reign == RulerInt.reigns))
        .join(Nation, Nation.name == RulerInt.nations)
        .where(Ruler.reign.ilike(f"%{reign_query}%"))
    )
    searchResults = session.exec(stmt).all()
    return searchResults

def chooseFromResults(results):
    
    if not results:
        print("No matches found for your search")
        return None
    
    while True:
        #Prints numbered list
        for i, (ruler, rulerint, nation) in enumerate(results, start = 1):
            print(f"({i}) {ruler.name} | Reign: {ruler.reign} | Nation: {nation.name}")
        
        #Asks user to pick a choice
        while True:
            rulerChoice = input("\nSelect a ruler by their number or enter 0 to quit: ")
            
            if not rulerChoice.isdigit():
                print("Invalid choice, please enter a number\n")
                continue
                
            rulerChoice = int(rulerChoice)
            
            if rulerChoice == 0:
                return None
            
            elif 1 <= rulerChoice <= len(results):
                ruler, rulerint, nation = results[rulerChoice - 1]
                return (ruler, nation)
            
            else:
                print("Invalid Choice\n")
    
def getSearchChoice(session: Session):
    
    while True:
    
        #Asks user how they want to search for a ruler
        print("\nHow do you want to search for the ruler?")
        print("(1) Search for ruler by name")
        print("(2) Search for ruler by nation")
        print("(3) Search for ruler by reign\n")
        searchChoice = input("Enter your choice: ")
        
        if searchChoice == "1":
            query = input("Enter ruler name: ")
            results = rulerSearch(session, query)
        
        elif searchChoice == "2":
            query = input("Enter nation name: ")
            results = nationSearch(session, query)
    
        elif searchChoice == "3":
            query = input("Enter ruler reign: ")
            results = reignSearch(session, query)
        
        else:
            print("Invalid Choice\n")
            continue
            
        selected = chooseFromResults(results)
        
        if selected:
            return selected
        else:
            retry = input("Would you like to try again? (Y/N): ").lower()

            if retry == 'y':
                continue
            else:
                return None

def chooseRuler(session: Session):
    
    selected = getSearchChoice(session)
        
    if selected:
        ruler, nation = selected
        print("\nYou chose: ")
        print(f"{ruler.name} | Reign: {ruler.reign} | Nation: {nation.name}")
        return ruler, nation
    
    else:
        print("No ruler selected.")
        return None