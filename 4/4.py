import sys
from PyQt6 import uic
from PyQt6.QtWidgets import QApplication, QMainWindow, QPushButton
from PyQt6.QtCore import QPoint, QTimer, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QCursor


class EscapingButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_container = parent
        self.setFixedSize(120, 40)
        self.setText("Нажми на меня!")
        self.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)

        # Таймер для проверки положения курсора
        self.escape_timer = QTimer()
        self.escape_timer.timeout.connect(self.check_cursor_proximity)
        self.escape_timer.start(50)  # Проверяем каждые 50ms

        self.escape_distance = 80  # Дистанция срабатывания убегания

    def check_cursor_proximity(self):
        if not self.parent_container:
            return

        # Получаем позицию курсора относительно контейнера
        cursor_pos = self.parent_container.mapFromGlobal(QCursor.pos())
        button_pos = self.pos()

        # Вычисляем расстояние между курсором и центром кнопки
        button_center = button_pos + QPoint(self.width() // 2, self.height() // 2)
        distance = ((cursor_pos.x() - button_center.x()) ** 2 +
                    (cursor_pos.y() - button_center.y()) ** 2) ** 0.5

        # Если курсор слишком близко - убегаем!
        if distance < self.escape_distance:
            self.escape_from_cursor(cursor_pos)

    def escape_from_cursor(self, cursor_pos):
        container_rect = self.parent_container.rect()

        # Вычисляем направление от курсора к кнопке
        button_center = self.pos() + QPoint(self.width() // 2, self.height() // 2)
        dx = button_center.x() - cursor_pos.x()
        dy = button_center.y() - cursor_pos.y()

        # Нормализуем направление
        distance = max(1, (dx ** 2 + dy ** 2) ** 0.5)
        dx /= distance
        dy /= distance

        # Вычисляем новую позицию (убегаем в противоположном направлении)
        escape_distance = 100
        new_x = button_center.x() + dx * escape_distance - self.width() // 2
        new_y = button_center.y() + dy * escape_distance - self.height() // 2

        # Ограничиваем позицию в пределах контейнера
        new_x = max(10, min(new_x, container_rect.width() - self.width() - 10))
        new_y = max(10, min(new_y, container_rect.height() - self.height() - 10))

        self.move(int(new_x), int(new_y))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('4.ui', self)

        # Создаем убегающую кнопку и добавляем в контейнер
        self.escaping_button = EscapingButton(self.buttonContainer)

        # Устанавливаем начальную позицию кнопки (по центру)
        self.center_button()

        # Обработчик нажатия на кнопку (на случай если удастся нажать)
        self.escaping_button.clicked.connect(self.on_button_clicked)

        # Скрываем поздравление изначально
        self.congratulationLabel.setVisible(False)

    def center_button(self):
        """Размещает кнопку по центру контейнера"""
        container_rect = self.buttonContainer.rect()
        button_size = self.escaping_button.size()

        x = (container_rect.width() - button_size.width()) // 2
        y = (container_rect.height() - button_size.height()) // 2

        self.escaping_button.move(x, y)

    def on_button_clicked(self):
        """Обработчик нажатия на кнопку"""
        print("Поздравляем! Вы смогли нажать на кнопку!")

        # Показываем поздравление в интерфейсе
        self.show_congratulations()

        # Останавливаем таймер убегания
        self.escaping_button.escape_timer.stop()

        # Меняем стиль кнопки на "побежденную"
        self.escaping_button.setStyleSheet("""
            QPushButton {
                background-color: #FF5722;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
        """)
        self.escaping_button.setText("Успех!")

    def show_congratulations(self):
        self.congratulationLabel.setText("""
            <html>
            <head/>
            <body>
            <p align="center">
            <span style=" font-size:18pt; font-weight:bold; color:#FF5722;">
            🎉 ПОЗДРАВЛЯЕМ! 🎉
            </span>
            </p>
            <p align="center">
            <span style=" font-size:14pt; color:#2196F3;">
            Вы смогли поймать убегающую кнопку!
            </span>
            </p>
            </body>
            </html>
        """)

        self.congratulationLabel.setVisible(True)

        self.animation = QPropertyAnimation(self.congratulationLabel, b"geometry")
        self.animation.setDuration(1000)
        self.animation.setEasingCurve(QEasingCurve.Type.OutBounce)

        # Начальное и конечное положение
        start_geometry = self.congratulationLabel.geometry()
        end_geometry = start_geometry

        # Немного увеличиваем для эффекта "появления"
        self.animation.setStartValue(start_geometry)
        self.animation.setEndValue(end_geometry)
        self.animation.start()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())