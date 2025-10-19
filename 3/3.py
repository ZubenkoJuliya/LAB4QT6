import sys
from PyQt6 import uic
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QPainter, QColor, QPolygon
import random


class DrawingArea(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.shapes = []
        self.setMinimumSize(600, 400)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.add_shape('circle', event.pos())
        elif event.button() == Qt.MouseButton.RightButton:
            self.add_shape('square', event.pos())
        self.update()
        self.setFocus()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Space:
            # Получаем глобальную позицию курсора и преобразуем в локальные координаты
            global_cursor_pos = self.cursor().pos()
            local_cursor_pos = self.mapFromGlobal(global_cursor_pos)

            # Проверяем, что курсор находится внутри виджета
            if self.rect().contains(local_cursor_pos):
                self.add_shape('triangle', local_cursor_pos)
                self.update()
            event.accept()
        else:
            super().keyPressEvent(event)

    def add_shape(self, shape_type, position):
        color = QColor(
            random.randint(0, 255),
            random.randint(0, 255),
            random.randint(0, 255)
        )
        size = random.randint(20, 80)
        self.shapes.append({
            'type': shape_type,
            'position': position,
            'size': size,
            'color': color
        })

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        for shape in self.shapes:
            painter.setBrush(shape['color'])
            painter.setPen(shape['color'])
            x = shape['position'].x() - shape['size'] // 2
            y = shape['position'].y() - shape['size'] // 2

            if shape['type'] == 'circle':
                painter.drawEllipse(x, y, shape['size'], shape['size'])
            elif shape['type'] == 'square':
                painter.drawRect(x, y, shape['size'], shape['size'])
            elif shape['type'] == 'triangle':
                half_size = shape['size'] // 2
                triangle = QPolygon([
                    shape['position'] + QPoint(0, -half_size),
                    shape['position'] + QPoint(-half_size, half_size),
                    shape['position'] + QPoint(half_size, half_size)
                ])
                painter.drawPolygon(triangle)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('3.ui', self)

        self.drawingArea.setFocus()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
