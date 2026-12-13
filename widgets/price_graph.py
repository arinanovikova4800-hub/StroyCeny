"""График цен: Canvas, Line, Ellipse."""
from datetime import datetime
from kivy.core.text import Label as CoreLabel
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.metrics import dp
from kivy.uix.widget import Widget
from model import period_trend
GRAY = (.32,.37,.42,1)

class PriceGraph(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.rows = []
        self.bind(pos=self.draw, size=self.draw)

    def set_data(self, rows):
        self.rows = rows
        self.draw()

    def draw_text(self, text, x, y, centered=False):
        label = CoreLabel(text=text, font_size=dp(12))
        label.refresh()
        w, h = label.texture.size
        Color(*GRAY)
        Rectangle(texture=label.texture,
                  pos=(x - w / 2 if centered else x, y - h / 2),
                  size=(w, h))

    def draw(self, *args):
        self.canvas.clear()
        left = self.x + dp(82)
        right = self.right - dp(49)
        bottom = self.y + dp(34)
        top = self.top - dp(18)
        if right <= left or top <= bottom:
            return

        with self.canvas:
            Color(0.96, 0.97, 0.97, 1)
            Rectangle(pos=self.pos, size=self.size)
            if not self.rows:
                self.draw_text('Нет данных', self.center_x, self.center_y, True)
                return
            prices = [row[1] for row in self.rows]
            low, high = min(prices), max(prices)
            padding = max((high - low) * 0.15, high * 0.02, 0.01)
            low, high = max(0, low - padding), high + padding

            # Горизонтальные линии сетки и значения цен.
            for i in range(5):
                y = bottom + (top - bottom) * i / 4
                value = low + (high - low) * i / 4
                Color(0.80, 0.84, 0.85, 1)
                Line(points=[left, y, right, y], width=1)
                self.draw_text(f'{value:.2f}', self.x + dp(5), y)
            Color(*GRAY)
            Line(points=[left, top, left, bottom, right, bottom], width=1.2)

            # Расчет координат каждой записи.
            points = []
            for i, price in enumerate(prices):
                x = (left + right) / 2 if len(prices) == 1 else (
                    left + i * (right - left) / (len(prices) - 1))
                y = bottom + (price - low) / (high - low) * (top - bottom)
                points.extend([x, y])

            # Красный — рост стоимости, зеленый — снижение.
            Color(*period_trend(self.rows)[1])
            if len(points) >= 4:
                Line(points=points, width=2)
            for x, y in zip(points[::2], points[1::2]):
                Ellipse(pos=(x - dp(3), y - dp(3)), size=(dp(6), dp(6)))

            # Подписи первой, средней и последней записей.
            indexes = sorted(set([0, len(prices)-1] if self.width < dp(400) else [0, (len(prices)-1)//2, len(prices)-1]))
            for i in indexes:
                stamp = datetime.fromisoformat(self.rows[i][0])
                fmt = '%H:%M:%S' if self.rows[0][0][:10] == self.rows[-1][0][:10] else '%d.%m'
                self.draw_text(stamp.strftime(fmt), points[i*2], bottom-dp(15), True)


