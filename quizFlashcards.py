from sqlmodel import Session, select
import databaseCreator
from flashcard import Flashcard
import random
import os

class QuizFlashcards:
    def __init__(self):
        pass

    def clearScreen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        
    def getFlashcardIDs(self):
        #Returns all flashcards IDs
        with Session(databaseCreator.engine) as session:
            flashcards = session.exec(select(Flashcard)).all()
            return [f.indexNum for f in flashcards]
        
    def getFlashcard(self, flashcardID):
        #Returns a single flashcard by ID
        with Session(databaseCreator.engine) as session:
            return session.get(Flashcard, flashcardID)
    
    def quiz(self):
        ids = self.getFlashcardIDs()
        
        if not ids:
            print("No flashcards found\n")
            return
        
        random.shuffle(ids)
        currentIndex = 0
        showingFront = True
        
        while True:
            flashcardID = ids[currentIndex]
            flashcard = self.getFlashcard(flashcardID)
            
            #Print current side
            self.clearScreen()
            
            if showingFront:
                print(f"\nFlashcard {currentIndex + 1}/{len(ids)}")
                print(f"{flashcard.front}")
            else:
                print(f"\nBack of Flashcard {currentIndex + 1}/{len(ids)}")
                print(f"{flashcard.back}")
    
            #Options            
            print("\nOptions:")
            print("(1) Flip flashcard")
            print("(2) Next flashcard")
            print("(3) Previous flashcard")
            print("(4) Shuffle flashcards")
            print("(0) Exit quiz")
            
            quizChoice = input("\nEnter choice: ")
            
            #Flips flashcard
            if quizChoice == "1":
                showingFront = not showingFront
            
            #Moves to next flashcard
            elif quizChoice == "2":
                currentIndex += 1
                showingFront = True
                
                if currentIndex >= len(ids):
                    print("\nNo more flashcards to test.\n")
                    input("Press enter to return to main menu")
                    return

            #Moves to prior flashcard
            elif quizChoice == "3":
                currentIndex -= 1
                showingFront = True

                if currentIndex < 0:
                    print("\nThis is the first flashcard. Cannot go back")
                    currentIndex = 0
            
            #Shuffles flashcards
            elif quizChoice == "4":
                random.shuffle(ids)
                currentIndex = 0
                showingFront = True
                
                print("Flashcards successfully shuffled\n")
                
            #Exit quiz
            elif quizChoice == "0":
                print("Exiting quiz.\n")
                return
            
            #Invalid choice
            else:
                print("Invalid choice\n")
                input("Press enter to continue")