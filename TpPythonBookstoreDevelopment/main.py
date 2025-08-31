from PyQt5.QtWidgets import QApplication, QMainWindow, QDialog, QWidget, QMessageBox, QTableWidget, QTableWidgetItem, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QRadioButton, QButtonGroup, QComboBox
from PyQt5.QtCore import Qt
import os
import sqlite3
from entities import Book

title_top = "Gestion de bibliothèque"
btnColor ="#1C1F26"
book_counter = 1
CATEGORIES = ["Roman", "Science-fiction", "Philosophie", "Histoire", "Poésie"]

DATA_DIR = "data"
DB_PATH = os.path.join(DATA_DIR, "library.db")

def get_connection():
    return sqlite3.connect(DB_PATH, timeout=10)  

def setup_files():
    os.makedirs(DATA_DIR, exist_ok=True) 

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id TEXT PRIMARY KEY,
                titre TEXT,
                auteur TEXT,
                categorie TEXT,
                date_publication INT,
                statut TEXT
            )
        """)
        conn.commit()
    finally:
        conn.close()  

def save_to_database(book):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO books (id, titre, auteur, categorie, date_publication, statut) 
            VALUES (?, ?, ?, ?, ?, ?)
        """, (book.book_id, book.titre, book.auteur, book.categorie, book.date_publication, book.statut))
        conn.commit()
    finally:
        conn.close()

def fetch_from_database():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books")
        rows = cursor.fetchall()
        return [
            Book(row[0], row[1], row[2], row[3], row[4], row[5]) for row in rows
        ]
    finally:
        conn.close()

def update_status_in_database(book_id, new_status):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE books SET statut = ? WHERE id = ?", (new_status, book_id))
        conn.commit()
    finally:
        conn.close()

def delete_from_database(book_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
        conn.commit()
    finally:
        conn.close()

# Fonctions et vues des bouttons/formulaires
class AddBookDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ajouter un livre")
        self.setGeometry(100, 100, 700, 300)

        main_layout = QVBoxLayout()
        header_label = QLabel("Ajouter un livre")
        header_label.setStyleSheet("background-color: #1C1F26; color: white; font-size: 16px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header_label)

        input_layout = QVBoxLayout()

        title_label = QLabel("Titre :")
        self.title_entry = QLineEdit()
        input_layout.addWidget(title_label)
        input_layout.addWidget(self.title_entry)

        author_label = QLabel("Auteur :")
        self.author_entry = QLineEdit()
        input_layout.addWidget(author_label)
        input_layout.addWidget(self.author_entry)

        category_label = QLabel("Catégorie :")
        self.category_combobox = QComboBox()
        self.category_combobox.addItems(["Choisir une catégorie"] + CATEGORIES)
        input_layout.addWidget(category_label)
        input_layout.addWidget(self.category_combobox)

        year_label = QLabel("Année :")
        self.year_entry = QLineEdit()
        input_layout.addWidget(year_label)
        input_layout.addWidget(self.year_entry)

        main_layout.addLayout(input_layout)

        button_layout = QHBoxLayout()
        save_button = QPushButton("Enregistrer")
        save_button.clicked.connect(self.save_book)
        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.close)

        button_layout.addWidget(save_button)
        button_layout.addWidget(close_button)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def save_book(self):
        titre = self.title_entry.text().strip()
        auteur = self.author_entry.text().strip()
        categorie = self.category_combobox.currentText()
        date_publication = self.year_entry.text().strip()

        if not titre or not auteur:
            QMessageBox.critical(self, "Erreur", "Le titre et l'auteur ne peuvent pas être vides.")
            return

        if not categorie or categorie == "Choisir une catégorie":
            QMessageBox.critical(self, "Erreur", "Veuillez sélectionner une catégorie valide.")
            return

        if not date_publication.isdigit() or len(date_publication) != 4:
            QMessageBox.critical(self, "Erreur", "Veuillez entrer une année valide (exemple : 2023).")
            return

        # Générer un ID unique
        global book_counter
        book_id = f"{book_counter:04}"
        book_counter += 1

        try:
            book = Book(book_id, titre, auteur, categorie, int(date_publication), "Disponible")
            save_to_database(book)
            QMessageBox.information(self, "Succès", f"Livre '{titre}' ajouté avec succès.")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'enregistrement en base de données : {e}")

        self.title_entry.clear()
        self.author_entry.clear()
        self.category_combobox.setCurrentIndex(0)
        self.year_entry.clear()

class BookListDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Liste des livres")
        self.setGeometry(100, 100, 900, 500)

        main_layout = QVBoxLayout()

        header_label = QLabel("Liste des livres")
        header_label.setStyleSheet("background-color: #1C1F26; color: white; font-size: 16px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header_label)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "Titre", "Auteur", "Catégorie", "Date", "Statut"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setColumnWidth(0, 50) 
        self.table.setColumnWidth(1, 200)  
        self.table.setColumnWidth(2, 150)  
        self.table.setColumnWidth(3, 100) 
        self.table.setColumnWidth(4, 80)  
        self.table.setColumnWidth(5, 100) 
        main_layout.addWidget(self.table)

        button_layout = QHBoxLayout()
        load_button = QPushButton("Charger")
        load_button.clicked.connect(self.load_books)
        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.close)

        button_layout.addWidget(load_button)
        button_layout.addWidget(close_button)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def load_books(self):
        self.table.setRowCount(0)
        try:
            books = fetch_from_database()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Échec de récupération des livres : {e}")
            return

        for book in books:
            row_position = self.table.rowCount()
            self.table.insertRow(row_position)
            self.table.setItem(row_position, 0, QTableWidgetItem(book.book_id))
            self.table.setItem(row_position, 1, QTableWidgetItem(book.titre))
            self.table.setItem(row_position, 2, QTableWidgetItem(book.auteur))
            self.table.setItem(
                row_position, 
                3, 
                QTableWidgetItem(book.categorie if book.categorie else "Non spécifié")
            )
            self.table.setItem(
                row_position, 
                4, 
                QTableWidgetItem(str(book.date_publication) if book.date_publication else "Inconnue")
            )
            self.table.setItem(row_position, 5, QTableWidgetItem(book.statut))

class BorrowBookDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Emprunter un livre")
        self.setGeometry(100, 100, 500, 120)

        main_layout = QVBoxLayout()

        header_label = QLabel("Emprunter un livre")
        header_label.setStyleSheet("background-color: #1C1F26; color: white; font-size: 16px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header_label)

        input_layout = QVBoxLayout()
        id_layout = QHBoxLayout()
        id_label = QLabel("ID du livre :")
        self.book_id_entry = QLineEdit()
        id_layout.addWidget(id_label)
        id_layout.addWidget(self.book_id_entry)
        input_layout.addLayout(id_layout)

        main_layout.addLayout(input_layout)
        button_layout = QHBoxLayout()
        borrow_button = QPushButton("Emprunter")
        borrow_button.clicked.connect(self.borrow_action)
        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.close)

        button_layout.addWidget(borrow_button)
        button_layout.addWidget(close_button)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def borrow_action(self):
        book_id = self.book_id_entry.text().strip()
        try:
            books = fetch_from_database()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Échec lors de la récupération des livres : {e}")
            return

        for book in books:
            if book.book_id == book_id:
                if book.statut == "Disponible":
                    try:
                        update_status_in_database(book_id, "Emprunté")
                        QMessageBox.information(self, "Succès", f"Livre '{book.titre}' emprunté avec succès.")
                        self.close()
                        return
                    except Exception as e:
                        QMessageBox.critical(self, "Erreur", f"Échec lors de la mise à jour de la base : {e}")
                        return
                else:
                    QMessageBox.critical(self, "Erreur", "Le livre est déjà emprunté.")
                    return

        QMessageBox.critical(self, "Erreur", "ID du livre introuvable.")

class ReturnBookDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Retourner un livre")
        self.setGeometry(100, 100, 500, 120)

        main_layout = QVBoxLayout()

        header_label = QLabel("Retourner un livre")
        header_label.setStyleSheet("background-color: #1C1F26; color: white; font-size: 16px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header_label)

        input_layout = QVBoxLayout()

        id_layout = QHBoxLayout()
        id_label = QLabel("ID du livre :")
        self.book_id_entry = QLineEdit()
        id_layout.addWidget(id_label)
        id_layout.addWidget(self.book_id_entry)
        input_layout.addLayout(id_layout)

        main_layout.addLayout(input_layout)

        button_layout = QHBoxLayout()
        return_button = QPushButton("Retourner")
        return_button.clicked.connect(self.return_action)
        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.close)

        button_layout.addWidget(return_button)
        button_layout.addWidget(close_button)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def return_action(self):
        book_id = self.book_id_entry.text().strip()

        try:
            books = fetch_from_database()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Échec lors de la récupération des livres : {e}")
            return

        for book in books:
            if book.book_id == book_id:
                if book.statut == "Emprunté":
                    try:
                        update_status_in_database(book_id, "Disponible")
                        QMessageBox.information(self, "Succès", f"Livre '{book.titre}' retourné avec succès.")
                        self.close()
                        return
                    except Exception as e:
                        QMessageBox.critical(self, "Erreur", f"Échec lors de la mise à jour en base : {e}")
                        return
                else:
                    QMessageBox.critical(self, "Erreur", "Le livre n'a pas été emprunté.")
                    return

        QMessageBox.critical(self, "Erreur", "ID du livre introuvable.")

class DeleteBookDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Supprimer un livre")
        self.setGeometry(100, 100, 500, 120)

        main_layout = QVBoxLayout()

        header_label = QLabel("Supprimer un livre")
        header_label.setStyleSheet("background-color: #1C1F26; color: white; font-size: 16px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header_label)

        input_layout = QVBoxLayout()

        id_layout = QHBoxLayout()
        id_label = QLabel("ID du livre :")
        self.book_id_entry = QLineEdit()
        id_layout.addWidget(id_label)
        id_layout.addWidget(self.book_id_entry)
        input_layout.addLayout(id_layout)

        main_layout.addLayout(input_layout)

        button_layout = QHBoxLayout()
        delete_button = QPushButton("Supprimer")
        delete_button.clicked.connect(self.delete_action)
        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.close)

        button_layout.addWidget(delete_button)
        button_layout.addWidget(close_button)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def delete_action(self):
        book_id = self.book_id_entry.text().strip()

        if not book_id:
            QMessageBox.critical(self, "Erreur", "Entrez l'ID du livre.")
            return

        try:
            books = fetch_from_database()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Échec lors de la récupération des livres : {e}")
            return

        for book in books:
            if book.book_id == book_id:
                try:
                    delete_from_database(book_id)
                    QMessageBox.information(self, "Succès", f"Livre '{book.titre}' supprimé avec succès.")
                    self.close()
                    return
                except Exception as e:
                    QMessageBox.critical(self, "Erreur", f"Échec lors de la suppression : {e}")
                    return

        QMessageBox.critical(self, "Erreur", "ID du livre introuvable.")

class SearchBookDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Rechercher un livre")
        self.setGeometry(100, 100, 600, 120)

        main_layout = QVBoxLayout()

        header_label = QLabel("Rechercher un livre")
        header_label.setStyleSheet("background-color: #1C1F26; color: white; font-size: 16px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header_label)

        input_layout = QVBoxLayout()

        id_layout = QHBoxLayout()
        id_label = QLabel("ID du livre :")
        self.book_id_entry = QLineEdit()
        id_layout.addWidget(id_label)
        id_layout.addWidget(self.book_id_entry)
        input_layout.addLayout(id_layout)

        main_layout.addLayout(input_layout)

        button_layout = QHBoxLayout()
        search_button = QPushButton("Rechercher")
        search_button.clicked.connect(self.search_action)
        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.close)

        button_layout.addWidget(search_button)
        button_layout.addWidget(close_button)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def search_action(self):
        book_id = self.book_id_entry.text().strip()

        if not book_id:
            QMessageBox.critical(self, "Erreur", "Veuillez entrer un ID de livre.")
            return

        try:
            books = fetch_from_database()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Échec lors de la récupération des livres : {e}")
            return

        for book in books:
            if book.book_id == book_id:
                QMessageBox.information(
                    self,
                    "Livre trouvé",
                    f"ID: {book.book_id}\n"
                    f"Titre: {book.titre}\n"
                    f"Auteur: {book.auteur}\n"
                    f"Catégorie: {book.categorie if book.categorie else 'Non spécifié'}\n"
                    f"Date: {book.date_publication if book.date_publication else 'Inconnue'}\n"
                    f"Statut: {book.statut}",
                )
                return

        QMessageBox.critical(self, "Erreur", "Livre non trouvé.")

class EditBookDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Modifier un livre")
        self.setGeometry(100, 100, 500, 400)

        self.book_id = None

        main_layout = QVBoxLayout()

        header_label = QLabel("Modifier un livre")
        header_label.setStyleSheet("background-color: #1C1F26; color: white; font-size: 16px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header_label)

        input_layout = QVBoxLayout()

        id_layout = QHBoxLayout()
        id_label = QLabel("ID du livre :")
        self.book_id_entry = QLineEdit()
        id_layout.addWidget(id_label)
        id_layout.addWidget(self.book_id_entry)
        input_layout.addLayout(id_layout)

        load_button = QPushButton("Charger le livre")
        load_button.clicked.connect(self.load_book)
        input_layout.addWidget(load_button)

        main_layout.addLayout(input_layout)

        fields_layout = QVBoxLayout()

        title_layout = QHBoxLayout()
        title_label = QLabel("Titre :")
        self.title_entry = QLineEdit()
        title_layout.addWidget(title_label)
        title_layout.addWidget(self.title_entry)
        fields_layout.addLayout(title_layout)

        author_layout = QHBoxLayout()
        author_label = QLabel("Auteur :")
        self.author_entry = QLineEdit()
        author_layout.addWidget(author_label)
        author_layout.addWidget(self.author_entry)
        fields_layout.addLayout(author_layout)

        category_layout = QHBoxLayout()
        category_label = QLabel("Catégorie :")
        self.category_combobox = QComboBox()
        self.category_combobox.addItems(["Non spécifié"] + CATEGORIES)
        category_layout.addWidget(category_label)
        category_layout.addWidget(self.category_combobox)
        fields_layout.addLayout(category_layout)

        year_layout = QHBoxLayout()
        year_label = QLabel("Année de publication :")
        self.year_entry = QLineEdit()
        year_layout.addWidget(year_label)
        year_layout.addWidget(self.year_entry)
        fields_layout.addLayout(year_layout)

        status_label = QLabel("Statut :")
        self.radio_available = QRadioButton("Disponible")
        self.radio_available.setChecked(True)
        self.radio_borrowed = QRadioButton("Emprunté")

        self.status_group = QButtonGroup(self)
        self.status_group.addButton(self.radio_available)
        self.status_group.addButton(self.radio_borrowed)

        status_layout = QHBoxLayout()
        status_layout.addWidget(self.radio_available)
        status_layout.addWidget(self.radio_borrowed)

        fields_layout.addWidget(status_label)
        fields_layout.addLayout(status_layout)

        main_layout.addLayout(fields_layout)

        button_layout = QHBoxLayout()
        save_button = QPushButton("Enregistrer")
        save_button.clicked.connect(self.save_changes)
        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.close)

        button_layout.addWidget(save_button)
        button_layout.addWidget(close_button)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def load_book(self):
        book_id = self.book_id_entry.text().strip()

        if not book_id:
            QMessageBox.critical(self, "Erreur", "Entrez l'ID du livre.")
            return

        try:
            books = fetch_from_database()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Échec lors de la récupération des livres : {e}")
            return

        for book in books:
            if book.book_id == book_id:
                self.book_id = book_id
                self.title_entry.setText(book.titre)
                self.author_entry.setText(book.auteur)
                self.category_combobox.setCurrentText(book.categorie if book.categorie else "Non spécifié")
                self.year_entry.setText(str(book.date_publication) if book.date_publication else "")
                self.radio_available.setChecked(book.statut == "Disponible")
                self.radio_borrowed.setChecked(book.statut == "Emprunté")
                return

        QMessageBox.critical(self, "Erreur", "Livre introuvable.")

    def save_changes(self):
        if not self.book_id:
            QMessageBox.critical(self, "Erreur", "Chargez un livre avant de sauvegarder.")
            return

        new_title = self.title_entry.text().strip()
        new_author = self.author_entry.text().strip()
        new_category = self.category_combobox.currentText()
        new_year = self.year_entry.text().strip()
        new_status = "Disponible" if self.radio_available.isChecked() else "Emprunté"

        if not new_title or not new_author:
            QMessageBox.critical(self, "Erreur", "Le titre et l'auteur ne peuvent pas être vides.")
            return

        if new_year and (not new_year.isdigit() or len(new_year) != 4):
            QMessageBox.critical(self, "Erreur", "Entrez une année valide (exemple : 2023).")
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE books 
                SET titre = ?, auteur = ?, categorie = ?, date_publication = ?, statut = ? 
                WHERE id = ?
                """,
                (new_title, new_author, new_category, new_year if new_year else None, new_status, self.book_id),
            )
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Succès", f"Livre '{self.book_id}' a été mis à jour.")
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Échec lors de la mise à jour : {e}")

class LibraryApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(title_top)
        self.setGeometry(100, 100, 600, 400)  
        self.setMinimumSize(400, 300)
        self.setMaximumSize(900, 800)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()

        header_label = QLabel("Bibliothèque Abdelmalek Essaâdi")
        header_label.setStyleSheet("font-size: 18px; color: white; background-color: #1C1F26; padding: 2px;")
        header_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header_label)

        button_layout = QVBoxLayout()

        btn_book_list = QPushButton("Liste des livres")
        btn_book_list.clicked.connect(self.open_book_list)
        btn_book_list.setStyleSheet("background-color: #3A4F7A; color: white; font-size: 14px;")
        button_layout.addWidget(btn_book_list)

        btn_search_book = QPushButton("Rechercher un livre")
        btn_search_book.clicked.connect(self.open_search_book)
        btn_search_book.setStyleSheet("background-color: #3A4F7A; color: white; font-size: 14px;")
        button_layout.addWidget(btn_search_book)

        btn_add_book = QPushButton("Ajouter un livre")
        btn_add_book.clicked.connect(self.open_add_book)
        btn_add_book.setStyleSheet("background-color: #3A4F7A; color: white; font-size: 14px;")
        button_layout.addWidget(btn_add_book)

        btn_edit_book = QPushButton("Modifier un livre")
        btn_edit_book.clicked.connect(self.open_edit_book)
        btn_edit_book.setStyleSheet("background-color: #3A4F7A; color: white; font-size: 14px;")
        button_layout.addWidget(btn_edit_book)

        btn_delete_book = QPushButton("Supprimer un livre")
        btn_delete_book.clicked.connect(self.open_delete_book)
        btn_delete_book.setStyleSheet("background-color: #3A4F7A; color: white; font-size: 14px;")
        button_layout.addWidget(btn_delete_book)

        btn_borrow_book = QPushButton("Emprunter un livre")
        btn_borrow_book.clicked.connect(self.open_borrow_book)
        btn_borrow_book.setStyleSheet("background-color: #3A4F7A; color: white; font-size: 14px;")
        button_layout.addWidget(btn_borrow_book)

        btn_return_book = QPushButton("Retourner un livre")
        btn_return_book.clicked.connect(self.open_return_book)
        btn_return_book.setStyleSheet("background-color: #3A4F7A; color: white; font-size: 14px;")
        button_layout.addWidget(btn_return_book)

        main_layout.addLayout(button_layout)
        central_widget.setStyleSheet("background-color: #f4f4f4;")
        central_widget.setLayout(main_layout)

    def open_book_list(self):
        dialog = BookListDialog(self)
        dialog.exec_()

    def open_search_book(self):
        dialog = SearchBookDialog(self)
        dialog.exec_()

    def open_add_book(self):
        dialog = AddBookDialog(self)
        dialog.exec_()

    def open_edit_book(self):
        dialog = EditBookDialog(self)
        dialog.exec_()

    def open_delete_book(self):
        dialog = DeleteBookDialog(self)
        dialog.exec_()

    def open_borrow_book(self):
        dialog = BorrowBookDialog(self)
        dialog.exec_()

    def open_return_book(self):
        dialog = ReturnBookDialog(self)
        dialog.exec_()


if __name__ == "__main__":
    import sys
    setup_files()
    app = QApplication(sys.argv)
    main_window = LibraryApp()
    main_window.show()
    sys.exit(app.exec_())
