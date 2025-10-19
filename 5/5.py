import os
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QKeyEvent, QPainter, QColor
from main_ui import Ui_MainWindow


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class UFOGame(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        self.ufo_size = 80
        self.move_step = 20

        self.create_ufo_with_image()

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.center_ufo()

    def create_ufo_with_image(self):
        self.ufo_label = QLabel(self.gameArea)
        self.ufo_label.setFixedSize(self.ufo_size, self.ufo_size)

        self.ufo_label.setStyleSheet("""
            QLabel {
                background: transparent;
                border: none;
            }
        """)

        try:
            image_path = resource_path("ufo.png")
            print(f"Пытаемся загрузить картинку из: {image_path}")
            print(f"Файл существует: {os.path.exists(image_path)}")

            pixmap = QPixmap(image_path)
            if pixmap.isNull():
                raise Exception("Не удалось загрузить картинку")

            pixmap = pixmap.scaled(
                self.ufo_size, self.ufo_size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.ufo_label.setPixmap(pixmap)
            print("Картинка успешно загружена!")

        except Exception as e:
            print(f"Ошибка загрузки картинки: {e}")
            print("Используем резервное изображение...")
            self.draw_ufo()


    def center_ufo(self):
        game_rect = self.gameArea.rect()
        x = (game_rect.width() - self.ufo_size) // 2
        y = (game_rect.height() - self.ufo_size) // 2
        self.ufo_label.move(x, y)
        self.update_position_label(x, y)

    def keyPressEvent(self, event: QKeyEvent):
        current_pos = self.ufo_label.pos()
        x, y = current_pos.x(), current_pos.y()

        if event.key() == Qt.Key.Key_Left:
            x -= self.move_step
        elif event.key() == Qt.Key.Key_Right:
            x += self.move_step
        elif event.key() == Qt.Key.Key_Up:
            y -= self.move_step
        elif event.key() == Qt.Key.Key_Down:
            y += self.move_step

        game_rect = self.gameArea.rect()
        if x > game_rect.width():
            x = -self.ufo_size
        elif x < -self.ufo_size:
            x = game_rect.width()
        if y > game_rect.height():
            y = -self.ufo_size
        elif y < -self.ufo_size:
            y = game_rect.height()

        self.ufo_label.move(x, y)
        self.update_position_label(x, y)

    def update_position_label(self, x, y):
        self.positionLabel.setText(
            f'<html><head/><body><p align="center">'
            f'<span style=" font-size:10pt; color:#ffff00;">'
            f'Позиция: X={x + self.ufo_size // 2}, Y={y + self.ufo_size // 2}'
            f'</span></p></body></html>'
        )


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = UFOGame()
    window.show()
    sys.exit(app.exec())