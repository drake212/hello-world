from __future__ import annotations

from dataclasses import dataclass, asdict
import json
from pathlib import Path
from typing import Dict, List, Optional


@dataclass
class Book:
    isbn: str
    title: str
    author: str
    total_copies: int = 1
    available_copies: int = 1


class LibraryManager:
    def __init__(self, db_path: str = "library_db.json") -> None:
        self.db_path = Path(db_path)
        self.books: Dict[str, Book] = {}
        self.loans: Dict[str, str] = {}
        self._load()

    def _load(self) -> None:
        if not self.db_path.exists():
            return
        data = json.loads(self.db_path.read_text(encoding="utf-8"))
        self.books = {
            item["isbn"]: Book(**item)
            for item in data.get("books", [])
        }
        self.loans = data.get("loans", {})

    def save(self) -> None:
        payload = {
            "books": [asdict(book) for book in self.books.values()],
            "loans": self.loans,
        }
        self.db_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    def add_book(self, isbn: str, title: str, author: str, copies: int = 1) -> str:
        if copies < 1:
            return "Le nombre d'exemplaires doit être au moins 1."

        if isbn in self.books:
            book = self.books[isbn]
            book.total_copies += copies
            book.available_copies += copies
            self.save()
            return f"Exemplaires ajoutés pour '{book.title}'."

        self.books[isbn] = Book(
            isbn=isbn,
            title=title,
            author=author,
            total_copies=copies,
            available_copies=copies,
        )
        self.save()
        return f"Livre '{title}' ajouté avec succès."

    def list_books(self) -> List[Book]:
        return sorted(self.books.values(), key=lambda book: (book.title.lower(), book.author.lower()))

    def borrow_book(self, isbn: str, member_name: str) -> str:
        book = self.books.get(isbn)
        if not book:
            return "Livre introuvable."
        if isbn in self.loans:
            return f"Livre déjà emprunté par {self.loans[isbn]}."
        if book.available_copies < 1:
            return "Aucun exemplaire disponible."

        book.available_copies -= 1
        self.loans[isbn] = member_name
        self.save()
        return f"'{book.title}' emprunté par {member_name}."

    def return_book(self, isbn: str) -> str:
        book = self.books.get(isbn)
        if not book:
            return "Livre introuvable."
        if isbn not in self.loans:
            return "Ce livre n'est pas actuellement emprunté."

        borrower = self.loans.pop(isbn)
        book.available_copies += 1
        self.save()
        return f"'{book.title}' rendu par {borrower}."

    def current_loans(self) -> Dict[str, str]:
        return dict(self.loans)


def _display_menu() -> None:
    print("\n=== Gestion de Bibliothèque ===")
    print("1. Ajouter un livre")
    print("2. Lister les livres")
    print("3. Emprunter un livre")
    print("4. Rendre un livre")
    print("5. Voir les emprunts en cours")
    print("0. Quitter")


def run_cli() -> None:
    manager = LibraryManager()

    while True:
        _display_menu()
        choice = input("Choisissez une option : ").strip()

        if choice == "1":
            isbn = input("ISBN : ").strip()
            title = input("Titre : ").strip()
            author = input("Auteur : ").strip()
            copies_raw = input("Nombre d'exemplaires (défaut 1) : ").strip() or "1"
            if not copies_raw.isdigit():
                print("Veuillez entrer un nombre valide.")
                continue
            print(manager.add_book(isbn, title, author, int(copies_raw)))

        elif choice == "2":
            books = manager.list_books()
            if not books:
                print("Aucun livre enregistré.")
                continue
            for book in books:
                print(
                    f"- {book.title} ({book.author}) | ISBN: {book.isbn} | "
                    f"Disponibles: {book.available_copies}/{book.total_copies}"
                )

        elif choice == "3":
            isbn = input("ISBN du livre : ").strip()
            member = input("Nom de l'adhérent : ").strip()
            print(manager.borrow_book(isbn, member))

        elif choice == "4":
            isbn = input("ISBN du livre : ").strip()
            print(manager.return_book(isbn))

        elif choice == "5":
            loans = manager.current_loans()
            if not loans:
                print("Aucun emprunt en cours.")
                continue
            for isbn, member in loans.items():
                book_title = manager.books[isbn].title if isbn in manager.books else "Livre supprimé"
                print(f"- {book_title} (ISBN {isbn}) emprunté par {member}")

        elif choice == "0":
            print("Au revoir !")
            break

        else:
            print("Option invalide. Réessayez.")


if __name__ == "__main__":
    run_cli()
