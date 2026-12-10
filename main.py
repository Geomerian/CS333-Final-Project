#Author: John G. Henkel
#Date: December 7, 2025

import databaseCreator
from manageFlashcards import ManageFlashcards
from quizFlashcards import QuizFlashcards
import os

def clearScreen():
    os.system('cls' if os.name == 'nt' else 'clear')
    
def menu():
    clearScreen()

    #Prints out different menu choices
    print("\n*** Flashcard Tester Menu (Version 5) ***")
    print("(1) Create New Flashcards")
    print("(2) Delete Flashcards")
    print("(3) Quiz Flashcards")
    print("(4) View Current Flashcards")
    print("(0) Exit Program\n")

    menuOption = input("Please enter your choice: ")

    if not menuOption.isdigit():
        print("Invalid choice, please enter a number\n")
        return None
    
    return "menuOption"

def main():
    
    databaseCreator.create_db_and_tables()
    databaseCreator.loadDatabase("database.csv")
    
    flashcardManager = ManageFlashcards()
    quizManager = QuizFlashcards()
    
    while True:
        option = menu()
        
        match option:
            case "1":
                flashcardManager.createFlashcard()
            case "2":
                flashcardManager.deleteFlashcard()
            case "3":
                quizManager.quiz()
            case "4":
                flashcardManager.displayFlashcards(pause = True)
            case "0":
                print("Exiting Program")
                break
            case _:
                print("Invalid Option\n")

if __name__ == "__main__":
    main()
    