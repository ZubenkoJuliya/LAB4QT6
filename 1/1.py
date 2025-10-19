import sys
import csv
from PyQt6 import uic
from PyQt6.QtWidgets import (QApplication, QMainWindow, QTableWidgetItem,
                             QHeaderView, QFileDialog, QMessageBox)
from PyQt6.QtGui import QColor


class OlympiadResults(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('1.ui', self)

        self.data = []
        self.filtered_data = []
        self.schools = set()
        self.classes = set()

        self.setup_ui()
        self.connect_signals()

    def setup_ui(self):
        self.resultsTable.setColumnCount(3)
        self.resultsTable.setHorizontalHeaderLabels(["Логин", "ФИО", "Суммарный балл"])

        header = self.resultsTable.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)

        self.schoolCombo.addItem("Все школы", None)
        self.classCombo.addItem("Все классы", None)

    def connect_signals(self):
        self.loadFileButton.clicked.connect(self.load_csv_file)
        self.applyFilterButton.clicked.connect(self.apply_filters)
        self.resetFilterButton.clicked.connect(self.reset_filters)

        self.schoolCombo.currentIndexChanged.connect(self.on_school_changed)
        self.schoolCombo.currentIndexChanged.connect(self.apply_filters)
        self.classCombo.currentIndexChanged.connect(self.apply_filters)

    def load_csv_file(self):
        """Загрузка CSV файла"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите CSV файл", "", "CSV Files (*.csv)"
        )

        if file_path:
            try:
                self.parse_csv_file(file_path)
                self.update_filters()
                self.apply_filters()
                self.statusLabel.setText("Файл загружен успешно")
                self.statusLabel.setStyleSheet("color: #4CAF50; font-weight: bold;")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить файл:\n{str(e)}")
                self.statusLabel.setText("Ошибка загрузки файла")
                self.statusLabel.setStyleSheet("color: #f44336; font-weight: bold;")

    def parse_csv_file(self, file_path):
        """Парсинг CSV файла"""
        self.data = []
        self.schools = set()
        self.classes = set()

        with open(file_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)

            for row in reader:
                if len(row) >= 8:
                    try:
                        place = row[0].strip()
                        user_name = row[1].strip().strip('"')
                        login = row[2].strip().strip('"')
                        total_score = int(row[7].strip().strip('"'))

                        school, class_num = self.extract_school_class(login)

                        if school and class_num:
                            self.schools.add(school)
                            self.classes.add(class_num)

                            self.data.append({
                                'place': place,
                                'user_name': user_name,
                                'login': login,
                                'total_score': total_score,
                                'school': school,
                                'class': class_num
                            })
                    except (ValueError, IndexError) as e:
                        print(f"Ошибка парсинга строки: {row}")
                        continue

    def extract_school_class(self, login):
        """Извлечение номера школы и класса из логина"""
        try:
            parts = login.split('-')
            if len(parts) >= 5:
                school = parts[2]
                class_num = parts[3]
                return school, class_num
        except:
            pass
        return None, None

    def update_filters(self):
        current_school = self.schoolCombo.currentData()
        current_class = self.classCombo.currentData()

        self.schoolCombo.clear()
        self.schoolCombo.addItem("Все школы", None)

        for school in sorted(self.schools):
            self.schoolCombo.addItem(f"Школа {school}", school)

        self.classCombo.clear()
        self.classCombo.addItem("Все классы", None)

        for class_num in sorted(self.classes):
            self.classCombo.addItem(f"Класс {class_num}", class_num)

        if current_school:
            index = self.schoolCombo.findData(current_school)
            if index >= 0:
                self.schoolCombo.setCurrentIndex(index)

        if current_class:
            index = self.classCombo.findData(current_class)
            if index >= 0:
                self.classCombo.setCurrentIndex(index)

    def on_school_changed(self):
        selected_school = self.schoolCombo.currentData()
        current_class = self.classCombo.currentData()

        self.classCombo.clear()
        self.classCombo.addItem("Все классы", None)

        if selected_school:
            school_classes = set()
            for item in self.data:
                if item['school'] == selected_school:
                    school_classes.add(item['class'])

            for class_num in sorted(school_classes):
                self.classCombo.addItem(f"Класс {class_num}", class_num)
        else:
            for class_num in sorted(self.classes):
                self.classCombo.addItem(f"Класс {class_num}", class_num)

        if current_class:
            index = self.classCombo.findData(current_class)
            if index >= 0:
                self.classCombo.setCurrentIndex(index)

    def apply_filters(self):
        selected_school = self.schoolCombo.currentData()
        selected_class = self.classCombo.currentData()

        self.filtered_data = self.data.copy()

        if selected_school:
            self.filtered_data = [item for item in self.filtered_data
                                  if item['school'] == selected_school]

        if selected_class:
            self.filtered_data = [item for item in self.filtered_data
                                  if item['class'] == selected_class]

        self.calculate_places()

        self.display_results()

        self.update_info_label()

    def calculate_places(self):
        if not self.filtered_data:
            return

        sorted_data = sorted(self.filtered_data, key=lambda x: x['total_score'], reverse=True)

        current_place = 1
        current_score = sorted_data[0]['total_score'] if sorted_data else 0

        for i, item in enumerate(sorted_data):
            if item['total_score'] < current_score:
                current_place = i + 1
                current_score = item['total_score']

            item['calculated_place'] = current_place

    def display_results(self):
        self.resultsTable.setRowCount(len(self.filtered_data))

        for row, item in enumerate(self.filtered_data):
            login_item = QTableWidgetItem(item['login'])
            self.resultsTable.setItem(row, 0, login_item)

            name_item = QTableWidgetItem(item['user_name'])
            self.resultsTable.setItem(row, 1, name_item)

            score_item = QTableWidgetItem(str(item['total_score']))
            self.resultsTable.setItem(row, 2, score_item)

            self.highlight_prize_places(row, item['calculated_place'])

    def highlight_prize_places(self, row, place):
        if place == 1:
            color = QColor(255, 255, 200)  # Золотой
        elif place == 2:
            color = QColor(240, 240, 240)  # Серебряный
        elif place == 3:
            color = QColor(255, 228, 181)  # Бронзовый
        else:
            return

        for col in range(3):
            item = self.resultsTable.item(row, col)
            if item:
                item.setBackground(color)

    def update_info_label(self):
        if not self.filtered_data:
            self.infoLabel.setText("Нет данных для отображения")
            return

        total_participants = len(self.filtered_data)
        first_place = len([item for item in self.filtered_data if item['calculated_place'] == 1])
        second_place = len([item for item in self.filtered_data if item['calculated_place'] == 2])
        third_place = len([item for item in self.filtered_data if item['calculated_place'] == 3])

        info_text = (f"Участников: {total_participants} | "
                     f"🥇: {first_place} | 🥈: {second_place} | 🥉: {third_place}")

        self.infoLabel.setText(info_text)

    def reset_filters(self):
        self.schoolCombo.setCurrentIndex(0)
        self.classCombo.setCurrentIndex(0)
        self.apply_filters()


def main():
    app = QApplication(sys.argv)
    window = OlympiadResults()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
