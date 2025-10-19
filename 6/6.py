import sys
import os
import sqlite3
import hashlib
from datetime import datetime

from PyQt6.QtWidgets import (QApplication, QMainWindow, QDialog, QMessageBox,
                             QTableWidgetItem, QHeaderView, QFileDialog,
                             QAbstractItemView)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.uic import loadUi


class DatabaseManager:
    def __init__(self):
        self.db_name = "libraryy.db"
        self.init_database()

    def init_database(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                year INTEGER NOT NULL,
                genre TEXT NOT NULL,
                image_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            self.create_user(cursor, "admin", "admin123")

        cursor.execute("SELECT COUNT(*) FROM books")
        if cursor.fetchone()[0] == 0:
            self.add_sample_books(cursor)
            print("✅ Добавлено 10 демонстрационных книг в базу данных")

        conn.commit()
        conn.close()

    def add_sample_books(self, cursor):
        sample_books = [
            ("Война и мир", "Лев Толстой", 1869, "Роман-эпопея", None),
            ("Преступление и наказание", "Федор Достоевский", 1866, "Психологический роман", None),
            ("Мастер и Маргарита", "Михаил Булгаков", 1967, "Фантастический роман", None),
            ("Евгений Онегин", "Александр Пушкин", 1833, "Роман в стихах", None),
            ("Отцы и дети", "Иван Тургенев", 1862, "Социально-психологический роман", None),

            ("1984", "Джордж Оруэлл", 1949, "Антиутопия", None),
            ("Убить пересмешника", "Харпер Ли", 1960, "Роман воспитания", None),
            ("Великий Гэтсби", "Фрэнсис Скотт Фицджеральд", 1925, "Роман", None),
            ("Гордость и предубеждение", "Джейн Остин", 1813, "Любовный роман", None),
            ("Над пропастью во ржи", "Джером Сэлинджер", 1951, "Роман", None),
        ]

        for book in sample_books:
            cursor.execute('''
                INSERT INTO books (title, author, year, genre, image_path)
                VALUES (?, ?, ?, ?, ?)
            ''', book)

    def create_user(self, cursor, username, password):
        password_hash = self.hash_password(password)
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def verify_user(self, username, password):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT password_hash FROM users WHERE username = ?",
            (username,)
        )
        result = cursor.fetchone()
        conn.close()

        if result:
            return result[0] == self.hash_password(password)
        return False

    def user_exists(self, username):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        result = cursor.fetchone()
        conn.close()

        return result is not None

    def register_user(self, username, password):
        if self.user_exists(username):
            return False, "Пользователь с таким логином уже существует"

        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        try:
            self.create_user(cursor, username, password)
            conn.commit()
            conn.close()
            return True, "Пользователь успешно зарегистрирован"
        except sqlite3.IntegrityError:
            conn.close()
            return False, "Ошибка при регистрации пользователя"

    def get_all_books(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books ORDER BY title")
        books = cursor.fetchall()
        conn.close()
        return books

    def search_books(self, title=None, author=None):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        query = "SELECT * FROM books WHERE 1=1"
        params = []

        if title:
            query += " AND title LIKE ?"
            params.append(f"%{title}%")

        if author:
            query += " AND author LIKE ?"
            params.append(f"%{author}%")

        query += " ORDER BY title"
        cursor.execute(query, params)
        books = cursor.fetchall()
        conn.close()
        return books

    def add_book(self, title, author, year, genre, image_path=None):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO books (title, author, year, genre, image_path)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, author, year, genre, image_path))

        conn.commit()
        conn.close()
        return True

    def update_book(self, book_id, title, author, year, genre, image_path=None):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE books 
            SET title = ?, author = ?, year = ?, genre = ?, image_path = ?
            WHERE id = ?
        ''', (title, author, year, genre, image_path, book_id))

        conn.commit()
        conn.close()
        return True

    def delete_book(self, book_id):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))

        conn.commit()
        conn.close()
        return True

    def get_book(self, book_id):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
        book = cursor.fetchone()
        conn.close()
        return book


class LoginDialog(QDialog):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        loadUi('login_ui.ui', self)

        self.setWindowTitle("Авторизация - Каталог библиотеки")

        self.buttonBox.accepted.connect(self.login)
        self.buttonBox.rejected.connect(self.reject)
        self.registerButton.clicked.connect(self.register)

        self.usernameEdit.setFocus()

    def login(self):
        username = self.usernameEdit.text().strip()
        password = self.passwordEdit.text()

        if not username or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
            return

        if self.db_manager.verify_user(username, password):
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль!")

    def register(self):
        username = self.usernameEdit.text().strip()
        password = self.passwordEdit.text()

        if not username or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
            return

        if len(password) < 4:
            QMessageBox.warning(self, "Ошибка", "Пароль должен содержать минимум 4 символа!")
            return

        success, message = self.db_manager.register_user(username, password)

        if success:
            QMessageBox.information(self, "Успех", message)
            self.usernameEdit.clear()
            self.passwordEdit.clear()
            self.usernameEdit.setFocus()
        else:
            QMessageBox.warning(self, "Ошибка", message)


class BookForm(QDialog):
    def __init__(self, db_manager, book_data=None):
        super().__init__()
        self.db_manager = db_manager
        self.book_data = book_data
        self.image_path = None

        loadUi('book_form.ui', self)

        if book_data:
            self.setWindowTitle("Редактирование книги")
            self.fill_form()
        else:
            self.setWindowTitle("Добавление книги")

        self.buttonBox.accepted.connect(self.validate_and_save)
        self.buttonBox.rejected.connect(self.reject)
        self.browseButton.clicked.connect(self.browse_image)

    def fill_form(self):
        self.titleEdit.setText(self.book_data[1])
        self.authorEdit.setText(self.book_data[2])
        self.yearSpin.setValue(self.book_data[3])

        genre_index = self.genreCombo.findText(self.book_data[4])
        if genre_index >= 0:
            self.genreCombo.setCurrentIndex(genre_index)

        if self.book_data[5]:
            self.imagePathEdit.setText(self.book_data[5])
            self.image_path = self.book_data[5]

    def browse_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение книги",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )

        if file_path:
            self.imagePathEdit.setText(file_path)
            self.image_path = file_path

    def validate_and_save(self):
        title = self.titleEdit.text().strip()
        author = self.authorEdit.text().strip()
        year = self.yearSpin.value()
        genre = self.genreCombo.currentText()

        if not title:
            QMessageBox.warning(self, "Ошибка", "Введите название книги!")
            return

        if not author:
            QMessageBox.warning(self, "Ошибка", "Введите автора книги!")
            return

        current_year = datetime.now().year
        if year > current_year:
            QMessageBox.warning(self, "Ошибка", f"Год издания не может быть больше {current_year}!")
            return

        self.accept()

    def get_data(self):
        return {
            'title': self.titleEdit.text().strip(),
            'author': self.authorEdit.text().strip(),
            'year': self.yearSpin.value(),
            'genre': self.genreCombo.currentText(),
            'image_path': self.image_path
        }


class BookView(QDialog):
    def __init__(self, book_data):
        super().__init__()
        self.book_data = book_data
        loadUi('book_view.ui', self)

        self.setWindowTitle(f"Просмотр: {book_data[1]}")
        self.display_book_data()

        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)

    def display_book_data(self):
        self.titleValue.setText(self.book_data[1])
        self.authorValue.setText(self.book_data[2])
        self.yearValue.setText(str(self.book_data[3]))
        self.genreValue.setText(self.book_data[4])

        image_path = self.book_data[5]
        if image_path and os.path.exists(image_path):
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(150, 200, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
                self.bookImage.setPixmap(pixmap)
                self.bookImage.setText("")
            else:
                self.bookImage.setText("Ошибка загрузки\nизображения")
        else:
            self.bookImage.setText("Нет изображения")


class LibraryApp(QMainWindow):
    def __init__(self, db_manager, username):
        super().__init__()
        self.db_manager = db_manager
        self.username = username
        self.current_books = []

        loadUi('library_ui.ui', self)

        self.setWindowTitle(f"Каталог библиотеки - {username}")

        self.setup_ui()

        self.connect_signals()

        self.load_books()

    def setup_ui(self):
        self.booksTable.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.booksTable.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.booksTable.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        header = self.booksTable.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Название
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Автор
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Год
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # Жанр

    def connect_signals(self):
        self.addButton.clicked.connect(self.add_book)
        self.editButton.clicked.connect(self.edit_book)
        self.deleteButton.clicked.connect(self.delete_book)
        self.viewButton.clicked.connect(self.view_book)
        self.refreshButton.clicked.connect(self.load_books)
        self.logoutButton.clicked.connect(self.logout)
        self.searchButton.clicked.connect(self.search_books)
        self.clearSearchButton.clicked.connect(self.clear_search)

        self.titleSearchEdit.returnPressed.connect(self.search_books)
        self.authorSearchEdit.returnPressed.connect(self.search_books)

    def load_books(self):
        self.current_books = self.db_manager.get_all_books()
        self.display_books(self.current_books)

    def display_books(self, books):
        self.booksTable.setRowCount(len(books))

        for row, book in enumerate(books):
            for col in range(5):  # ID, Название, Автор, Год, Жанр
                item = QTableWidgetItem(str(book[col]))
                self.booksTable.setItem(row, col, item)

    def get_selected_book_id(self):
        selected_rows = self.booksTable.selectionModel().selectedRows()
        if not selected_rows:
            return None

        row = selected_rows[0].row()
        item = self.booksTable.item(row, 0)  # Колонка с ID
        return int(item.text()) if item else None

    def get_selected_book_data(self):
        book_id = self.get_selected_book_id()
        if not book_id:
            return None

        for book in self.current_books:
            if book[0] == book_id:
                return book
        return None

    def add_book(self):
        form = BookForm(self.db_manager)
        if form.exec() == QDialog.DialogCode.Accepted:
            data = form.get_data()
            self.db_manager.add_book(
                data['title'],
                data['author'],
                data['year'],
                data['genre'],
                data['image_path']
            )
            self.load_books()
            QMessageBox.information(self, "Успех", "Книга успешно добавлена!")

    def edit_book(self):
        book_data = self.get_selected_book_data()
        if not book_data:
            QMessageBox.warning(self, "Ошибка", "Выберите книгу для редактирования!")
            return

        form = BookForm(self.db_manager, book_data)
        if form.exec() == QDialog.DialogCode.Accepted:
            data = form.get_data()
            self.db_manager.update_book(
                book_data[0],  # ID
                data['title'],
                data['author'],
                data['year'],
                data['genre'],
                data['image_path']
            )
            self.load_books()
            QMessageBox.information(self, "Успех", "Книга успешно обновлена!")

    def delete_book(self):
        book_id = self.get_selected_book_id()
        if not book_id:
            QMessageBox.warning(self, "Ошибка", "Выберите книгу для удаления!")
            return

        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы уверены, что хотите удалить выбранную книгу?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.db_manager.delete_book(book_id)
            self.load_books()
            QMessageBox.information(self, "Успех", "Книга успешно удалена!")

    def view_book(self):
        book_data = self.get_selected_book_data()
        if not book_data:
            QMessageBox.warning(self, "Ошибка", "Выберите книгу для просмотра!")
            return

        view = BookView(book_data)
        view.exec()

    def search_books(self):
        title = self.titleSearchEdit.text().strip()
        author = self.authorSearchEdit.text().strip()

        books = self.db_manager.search_books(
            title if title else None,
            author if author else None
        )

        self.display_books(books)

    def clear_search(self):
        self.titleSearchEdit.clear()
        self.authorSearchEdit.clear()
        self.load_books()

    def logout(self):
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы уверены, что хотите выйти?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.close()


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    db_manager = DatabaseManager()

    login_dialog = LoginDialog(db_manager)

    if login_dialog.exec() == QDialog.DialogCode.Accepted:
        username = login_dialog.usernameEdit.text()

        main_window = LibraryApp(db_manager, username)
        main_window.show()

        sys.exit(app.exec())
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
