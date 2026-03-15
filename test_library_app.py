import tempfile
import unittest
from pathlib import Path

from library_app import LibraryManager


class TestLibraryManager(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tempdir.name) / "test_db.json"
        self.manager = LibraryManager(str(self.db_path))

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def test_add_and_list_books(self) -> None:
        message = self.manager.add_book("123", "Le Petit Prince", "Antoine de Saint-Exupéry", 2)
        self.assertIn("ajouté", message)

        books = self.manager.list_books()
        self.assertEqual(len(books), 1)
        self.assertEqual(books[0].available_copies, 2)

    def test_borrow_and_return_book(self) -> None:
        self.manager.add_book("123", "Dune", "Frank Herbert", 1)

        borrow_msg = self.manager.borrow_book("123", "Alice")
        self.assertIn("emprunté", borrow_msg)
        self.assertEqual(self.manager.books["123"].available_copies, 0)

        return_msg = self.manager.return_book("123")
        self.assertIn("rendu", return_msg)
        self.assertEqual(self.manager.books["123"].available_copies, 1)

    def test_persistence(self) -> None:
        self.manager.add_book("999", "Foundation", "Isaac Asimov", 1)
        self.manager.borrow_book("999", "Bob")

        reloaded = LibraryManager(str(self.db_path))
        self.assertIn("999", reloaded.books)
        self.assertEqual(reloaded.loans.get("999"), "Bob")


if __name__ == "__main__":
    unittest.main()
