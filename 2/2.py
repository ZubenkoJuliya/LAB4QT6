import sys
import sqlite3
from datetime import datetime
from PyQt6 import uic
from PyQt6.QtWidgets import (QApplication, QMainWindow, QDialog, QMessageBox,
                             QTableWidgetItem, QHeaderView)
from PyQt6.QtCore import Qt


class DatabaseManager:
    def __init__(self, db_path='films_db.sqlite'):
        self.db_path = db_path
        self.connection = None
        self.connect()

    def connect(self):
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.execute("PRAGMA foreign_keys = ON")
        except sqlite3.Error as e:
            QMessageBox.critical(None, "Ошибка базы данных", f"Не удалось подключиться к базе данных:\n{str(e)}")

    def get_table_columns(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("PRAGMA table_info(films)")
            columns = [column[1] for column in cursor.fetchall()]
            return columns
        except sqlite3.Error as e:
            print(f"Ошибка получения структуры таблицы: {e}")
            return ['id', 'title', 'year', 'duration', 'genre']

    def get_all_films(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT f.id, f.title, f.year, f.duration, g.title as genre_name 
                FROM films f 
                LEFT JOIN genres g ON f.genre = g.id 
                ORDER BY f.title
            ''')
            films = cursor.fetchall()
            return films
        except sqlite3.Error as e:
            QMessageBox.critical(None, "Ошибка базы данных", f"Не удалось загрузить фильмы:\n{str(e)}")
            return []

    def get_genres(self):
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT id, title FROM genres ORDER BY title")
            genres = cursor.fetchall()
            return genres
        except sqlite3.Error as e:
            QMessageBox.critical(None, "Ошибка базы данных", f"Не удалось загрузить жанры:\n{str(e)}")
            return []

    def add_film(self, title, year, duration, genre_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO films (title, year, duration, genre) 
                VALUES (?, ?, ?, ?)
            ''', (title, year, duration, genre_id))
            self.connection.commit()
            return True, "Фильм успешно добавлен"
        except sqlite3.Error as e:
            return False, f"Ошибка при добавлении фильма:\n{str(e)}"

    def update_film(self, film_id, title, year, duration, genre_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                UPDATE films 
                SET title = ?, year = ?, duration = ?, genre = ? 
                WHERE id = ?
            ''', (title, year, duration, genre_id, film_id))
            self.connection.commit()
            return True, "Фильм успешно обновлен"
        except sqlite3.Error as e:
            return False, f"Ошибка при обновлении фильма:\n{str(e)}"

    def delete_film(self, film_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM films WHERE id = ?", (film_id,))
            self.connection.commit()
            return True, "Фильм успешно удален"
        except sqlite3.Error as e:
            return False, f"Ошибка при удалении фильма:\n{str(e)}"

    def get_film(self, film_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT f.id, f.title, f.year, f.duration, f.genre, g.title as genre_name 
                FROM films f 
                LEFT JOIN genres g ON f.genre = g.id 
                WHERE f.id = ?
            ''', (film_id,))
            return cursor.fetchone()
        except sqlite3.Error as e:
            QMessageBox.critical(None, "Ошибка базы данных", f"Не удалось загрузить фильм:\n{str(e)}")
            return None


class FilmForm(QDialog):
    def __init__(self, db_manager, film_data=None):
        super().__init__()
        uic.loadUi('film_form.ui', self)
        self.db_manager = db_manager
        self.film_data = film_data

        self.setup_ui()
        self.connect_signals()

        if film_data:
            self.setWindowTitle("Редактирование фильма")
            self.fill_form()
        else:
            self.setWindowTitle("Добавление фильма")

    def setup_ui(self):
        genres = self.db_manager.get_genres()
        for genre_id, genre_name in genres:
            self.genreCombo.addItem(genre_name, genre_id)

        current_year = datetime.now().year
        self.yearSpin.setValue(current_year)

    def connect_signals(self):
        self.saveButton.clicked.connect(self.save_film)
        self.cancelButton.clicked.connect(self.reject)

    def fill_form(self):
        if self.film_data:
            self.titleEdit.setText(self.film_data[1])
            self.yearSpin.setValue(self.film_data[2])
            self.lengthSpin.setValue(self.film_data[3])

            genre_id = self.film_data[4]
            index = self.genreCombo.findData(genre_id)
            if index >= 0:
                self.genreCombo.setCurrentIndex(index)

    def validate_form(self):
        title = self.titleEdit.text().strip()
        year = self.yearSpin.value()
        duration = self.lengthSpin.value()

        if not title:
            QMessageBox.warning(self, "Ошибка", "Введите название фильма!")
            self.titleEdit.setFocus()
            return False

        current_year = datetime.now().year
        if year > current_year:
            QMessageBox.warning(self, "Ошибка", f"Год выпуска не может быть больше {current_year}!")
            self.yearSpin.setFocus()
            return False

        if year < 1888:
            QMessageBox.warning(self, "Ошибка", "Год выпуска не может быть меньше 1888!")
            self.yearSpin.setFocus()
            return False

        if duration <= 0:
            QMessageBox.warning(self, "Ошибка", "Длительность фильма должна быть положительным числом!")
            self.lengthSpin.setFocus()
            return False

        if duration > 1000:
            QMessageBox.warning(self, "Ошибка", "Длительность фильма не может превышать 1000 минут!")
            self.lengthSpin.setFocus()
            return False

        return True

    def save_film(self):
        if not self.validate_form():
            return

        title = self.titleEdit.text().strip()
        year = self.yearSpin.value()
        duration = self.lengthSpin.value()
        genre_id = self.genreCombo.currentData()

        if self.film_data:
            success, message = self.db_manager.update_film(
                self.film_data[0], title, year, duration, genre_id
            )
        else:
            success, message = self.db_manager.add_film(
                title, year, duration, genre_id
            )

        if success:
            QMessageBox.information(self, "Успех", message)
            self.accept()
        else:
            QMessageBox.critical(self, "Ошибка", message)


class FilmsApp(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('2.ui', self)

        self.db_manager = DatabaseManager()
        self.current_films = []

        self.setup_ui()
        self.connect_signals()
        self.load_films()

    def setup_ui(self):
        columns = self.db_manager.get_table_columns()

        display_columns = []
        column_mapping = {
            'id': 'ID',
            'title': 'Название',
            'year': 'Год выпуска',
            'duration': 'Длительность (мин)',
            'genre': 'Жанр'
        }

        for col in columns:
            display_columns.append(column_mapping.get(col, col))

        self.filmsTable.setColumnCount(len(display_columns))
        self.filmsTable.setHorizontalHeaderLabels(display_columns)

        header = self.filmsTable.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)

        self.filmsTable.setColumnHidden(0, True)

    def connect_signals(self):
        self.addButton.clicked.connect(self.add_film)
        self.editButton.clicked.connect(self.edit_film)
        self.deleteButton.clicked.connect(self.delete_film)
        self.refreshButton.clicked.connect(self.load_films)

    def load_films(self):
        self.current_films = self.db_manager.get_all_films()
        self.display_films()
        self.update_status(f"Загружено фильмов: {len(self.current_films)}")

    def display_films(self):
        self.filmsTable.setRowCount(len(self.current_films))

        for row, film in enumerate(self.current_films):
            for col, value in enumerate(film):
                item = QTableWidgetItem(str(value))

                if col in [0, 2, 3]:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                self.filmsTable.setItem(row, col, item)

    def get_selected_film_id(self):
        selected_rows = self.filmsTable.selectionModel().selectedRows()
        if not selected_rows:
            return None

        row = selected_rows[0].row()
        item = self.filmsTable.item(row, 0)
        return int(item.text()) if item else None

    def get_selected_film_data(self):
        film_id = self.get_selected_film_id()
        if not film_id:
            return None

        return self.db_manager.get_film(film_id)

    def add_film(self):
        form = FilmForm(self.db_manager)
        if form.exec() == QDialog.DialogCode.Accepted:
            self.load_films()

    def edit_film(self):
        film_data = self.get_selected_film_data()
        if not film_data:
            QMessageBox.warning(self, "Ошибка", "Выберите фильм для редактирования!")
            return

        form = FilmForm(self.db_manager, film_data)
        if form.exec() == QDialog.DialogCode.Accepted:
            self.load_films()

    def delete_film(self):
        film_id = self.get_selected_film_id()
        if not film_id:
            QMessageBox.warning(self, "Ошибка", "Выберите фильм для удаления!")
            return

        reply = QMessageBox.question(
            self,
            "Подтверждение удаления",
            "Вы уверены, что хотите удалить выбранный фильм?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success, message = self.db_manager.delete_film(film_id)
            if success:
                QMessageBox.information(self, "Успех", message)
                self.load_films()
            else:
                QMessageBox.critical(self, "Ошибка", message)

    def update_status(self, message):
        self.statusLabel.setText(message)


def main():
    app = QApplication(sys.argv)
    window = FilmsApp()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
