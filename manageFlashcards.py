from sqlmodel import Session, select
import databaseCreator

from flashcard import Flashcard
from searchAttribute import chooseRuler

from dynasty import Dynasty
from era import Era
from regions import Regions
from regionsInt import RegionsInt

import os


class ManageFlashcards:
    def __init__(self):
        pass
    
    def clearScreen(self):
       os.system('cls' if os.name == 'nt' else 'clear')
    
    def getDynastyInfo(self, session: Session, dynastyName):
        
        if not dynastyName:
            return None, None
        
        dynasty = session.exec(select(Dynasty).where(Dynasty.name == dynastyName)).first()
    
        return dynasty.name, dynasty.founded
    def getRegionsInfo(self, session: Session, rulerName):
        
        stmt = (
            select(Regions)
            .join(RegionsInt, Regions.location == RegionsInt.location)
            .where(RegionsInt.rulers == rulerName)
        )
        return session.exec(stmt).all()
    
    def createFlashcard(self):
        
        while True:

            self.clearScreen()
            
            with Session(databaseCreator.engine) as session:
            
                #Select a ruler for the front face
                print("Please select the ruler you want on the front of the flashcard")
                result = chooseRuler(session)
                
                if not result:
                    return None
                
                ruler, nation = result
        
                #Select an attribute for the back face
                print("\nPlease select the corresponding attribute you want on the back of the flashcard")
                print("(1) Title")
                print("(2) Nation Longevity")
                print("(3) Era Name")
                print("(4) Era Range")
                print("(5) Dynasty")
                print("(6) Dynasty Founded")
                print("(7) Biome")
                print("(8) Location\n")
                
                attributeChoice = input("Enter your choice: ")
    
                match attributeChoice:
                    case "1":
                        backAttribute = ruler.title
                    case "2":
                        backAttribute = nation.longevity
                    case "3":
                        backAttribute = ruler.era
                    case "4":
                        rulerEra = session.get(Era, ruler.era)
                        backAttribute = rulerEra.eraRange
                    case "5":
                        backAttribute = self.getDynastyInfo(session, ruler.dynasty)[0] or "N/A"
                    case "6":
                        backAttribute = self.getDynastyInfo(session, ruler.dynasty)[1] or "N/A"
                    case "7":
                        rulerRegions = self.getRegionsInfo(session, ruler.name)
                        backAttribute = ", ".join(r.biome for r in rulerRegions)
                    case "8":
                        rulerRegions = self.getRegionsInfo(session, ruler.name)
                        backAttribute = ", ".join(r.location for r in rulerRegions)
                    case _:
                        print("Invalid Option\n")
                        continue
                    
                attributeLabels = {
                    "1": "Title",
                    "2": "Nation Longevity",
                    "3": "Era Name",
                    "4": "Era Range",
                    "5": "Dynasty",
                    "6": "Dynasty Founded",
                    "7": "Biome",
                    "8": "Location"  
                }
                label = attributeLabels.get(attributeChoice)
                
                #Creates flashcard from chosen front and back
                flashcardFront = f"Identify {label}: {ruler.name} ({ruler.reign}), {nation.name}" 
                flashcardBack = f"{label}: {backAttribute}"
                flashcard = Flashcard(front = flashcardFront, back = flashcardBack)
                
                #Adds flashcard to database
                session.add(flashcard)
                session.commit()
                session.refresh(flashcard)
                    
                print(f"Flashcard created: {flashcard.front} | {flashcard.back}")
                
                #for debugging (delete later)
                self.displayFlashcards()
            
            while True:    
                continueChoice = input("\nWould you like to create another flashcard? (Y/N): ").lower()
                if continueChoice == "y":
                    break
                elif continueChoice == "n":
                    return
                else:
                    print("Invalid Option")
    
    def displayFlashcards(self, pause = False):
        
        with Session(databaseCreator.engine) as session:
            flashcards = session.exec(select(Flashcard)).all()
        
            if not flashcards:
                print("No flashcards found")
                return
            
            print("\nCurrent flashcards: ")
            for f in flashcards:
                print(f"{f.indexNum}: {f.front} | {f.back}")
                
            if pause:
                input("\nPress enter to return to the Main Menu")

    def deleteFlashcard(self):

        while True:

            with Session(databaseCreator.engine) as session:
                
                #Gets the flashcards to delete
                flashcards = session.exec(select(Flashcard)).all()
    
                if not flashcards:
                    print("No flashcards to delete\n")
                    return
                
                self.displayFlashcards()            
    
                #Gets deletion choice
                print("\nDo you want to delete a specific flashcard (1), delete all the flashcards (2), or cancel (0)?")
                deletionChoice = input("Enter your choice: ")
    
                #Checks for validity
                if deletionChoice not in ("0", "1", "2"):
                    print("Invalid Option\n")
                    continue
    
                #Cancels Deletion
                elif deletionChoice == "0":
                    print("Deletion cancelled\n")
                    input("Press enter to return to main menu")
                    return
                
                #Single Deletion
                elif deletionChoice == "1":
                    while True:
                        singleChoice = input("Enter the flashcard number to delete or enter 0 to cancel: ")
                        
                        if not singleChoice.isdigit():
                            print("Invalid Option. Please enter a number\n")
                            continue
        
                        singleChoice = int(singleChoice)
                        
                        if singleChoice == 0:
                            print("Deletion cancelled\n")
                            break

                        flashcards = session.exec(select(Flashcard)).all()    
                        validIds = [f.indexNum for f in flashcards]
                        
                        if singleChoice not in validIds:
                            print(f"No flashcard with number {singleChoice} found. Please try again\n")
                            continue
                        
                        #Deletes the flashcard
                        deletionFlashcard = session.get(Flashcard, singleChoice)
                        session.delete(deletionFlashcard)
                        session.commit()
                        
                        self.clearScreen()
                        
                        print(f"Flashcard {singleChoice} successfully deleted")
        
                        self.displayFlashcards()
                        
                        while True:
                            continueChoice = input("\nWould you like to delete another flashcard? (Y/N): ").lower()
                            
                            if continueChoice == "y":
                                break
                            elif continueChoice == "n":
                                return
                            else:
                                print("Invalid Option")
                    
                #Deletes all flashcards
                elif deletionChoice == "2":
                    for card in flashcards:
                        session.delete(card)
                        
                    session.commit()
                    print("All flashcards have been successfully deleted\n")
                    input("Press enter to continue")
                    return