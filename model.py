"""Данные, проверка ввода и прикладная логика мониторинга цен."""
from datetime import datetime, timedelta
from pathlib import Path
import csv
import json
import math


def positive_number(text: str) -> float:
    """Проверить цену и округлить её до копеек."""
    try:
        value = float(text.strip().replace(',', '.'))
    except ValueError:
        raise ValueError('Введите числовую цену, например 650,50.') from None
    if not math.isfinite(value) or not 0 < value <= 1e12 or round(value, 2) <= 0:
        raise ValueError('Введите положительное число до 1 трлн.')
    return round(value, 2)


def money(value: float) -> str:
    """Представить цену в рублях."""
    return f'{value:,.2f}'.replace(',', ' ').replace('.', ',') + ' руб.'


def trend(rows):
    """Сравнить две последние цены и определить цвет."""
    if len(rows) < 2:
        return 'Недостаточно данных', (.35, .39, .43, 1)
    old, new = rows[-2][1], rows[-1][1]
    change = (new - old) / old * 100
    if new > old:
        return f'Рост: +{change:.1f}%', (.76, .19, .16, 1)
    if new < old:
        return f'Снижение: {change:.1f}%', (.10, .49, .29, 1)
    return 'Без изменений: 0%', (.35, .39, .43, 1)

def period_trend(rows):
    """Сравнить первую и последнюю цену видимой части графика."""
    return trend([rows[0], rows[-1]] if len(rows) > 1 else rows)


class JsonRepository:
    """Хранение списка и настроек в одном атомарно обновляемом JSON."""
    def __init__(self, path: Path):
        """Установить путь к данным."""
        self.path = path

    def load(self) -> tuple:
        """Загрузить сохранённые данные или создать демонстрационные."""
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding='utf-8'))
            return data['history'], data['thresholds']
        sample = {'Цемент М500 (мешок 50 кг)': [550, 570, 600, 590, 620, 650],
                  'Кирпич (шт.)': [27, 26, 25, 26, 25, 24],
                  'Арматура (т)': [54000, 55500, 56000, 57000, 56000, 58000]}
        history = {name: [[(datetime.now()-timedelta(days=(len(prices)-i-1)*3)).isoformat(timespec='seconds'), p] for i,p in enumerate(prices)] for name,prices in sample.items()}
        self.save(history, {})
        return history, {}

    def save(self, history: dict, thresholds: dict) -> None:
        """Записать данные во временный файл, затем заменить основной."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix('.tmp')
        tmp.write_text(json.dumps({'history':history,'thresholds':thresholds}, ensure_ascii=False, indent=2), encoding='utf-8')
        tmp.replace(self.path)


def export_csv(history, path):
    """Записать историю цен в CSV."""
    with path.open('w', encoding='utf-8-sig', newline='') as file:
        writer = csv.writer(file, delimiter=';')
        writer.writerow(['Материал', 'Дата', 'Цена, руб.'])
        for name, rows in history.items():
            safe = "'" + name if name.startswith(('=', '+', '-', '@')) else name
            for date, price in rows:
                writer.writerow([safe, date, f'{price:.2f}'.replace('.', ',')])


class PriceMonitor:
    """Работа с материалами, ценами и порогами."""
    def __init__(self, repository):
        self.repository = repository
        self.history, self.thresholds = repository.load()

    def threshold_reached(self, name):
        """Проверить, достигла ли последняя цена порога."""
        limit = self.thresholds.get(name)
        return limit is not None and self.history[name][-1][1] >= limit

    def _commit(self, history: dict, thresholds: dict) -> None:
        """Обновить состояние только после успешной записи на диск."""
        self.repository.save(history, thresholds)
        self.history, self.thresholds = history, thresholds

    def add_material(self, name: str, unit: str, price: str) -> str:
        """Добавить новый материал с первой ценой."""
        if not name.strip() or not unit.strip() or len(name.strip()) > 60 or len(unit.strip()) > 30:
            raise ValueError('Укажите название (до 60 символов) и единицу (до 30).')
        key = f'{name.strip()} ({unit.strip()})'
        row = [datetime.now().isoformat(timespec='seconds'), positive_number(price)]
        if any(key.casefold() == item.casefold() for item in self.history):
            raise ValueError('Такой материал уже есть.')
        self._commit({**self.history, key:[row]}, self.thresholds.copy())
        return key

    def add_price(self, name: str, text: str) -> bool:
        """Добавить запись цены, сохранить и проверить порог."""
        value = positive_number(text)
        row = [datetime.now().isoformat(timespec='seconds'), value]
        self._commit({**self.history, name:self.history[name]+[row]}, self.thresholds.copy())
        return self.threshold_reached(name)

    def set_threshold(self, name: str, text: str) -> bool:
        """Установить порог; пустое поле отключает его."""
        thresholds = self.thresholds.copy()
        if text.strip():
            thresholds[name] = positive_number(text)
        else:
            thresholds.pop(name, None)
        self._commit(self.history.copy(), thresholds)
        return self.threshold_reached(name)

    def export(self, path: Path) -> None:
        """Выгрузить историю всех материалов."""
        export_csv(self.history, path)
