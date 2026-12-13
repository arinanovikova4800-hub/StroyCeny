"""Точка входа РГР МиСПИС, вариант 40."""
from pathlib import Path
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, NoTransition
from kivy.utils import platform
from kivymd.app import MDApp
from model import PriceMonitor, JsonRepository, money
from screens.materials_screen import MaterialsScreen
from screens.detail_screen import DetailScreen
from screens.history_screen import HistoryScreen
from screens.settings_screen import SettingsScreen
from widgets.common import message, MODERN

class StroyCenyApp(MDApp):
    """Приложение мониторинга стоимости строительных материалов."""
    def build(self):
        """Настроить тему, хранилище, экраны и хранилище."""
        self.title='СтройЦены — вариант 40';self.theme_cls.theme_style='Light'
        if not MODERN: self.theme_cls.primary_palette='Teal'
        Window.clearcolor=(.97,.98,.98,1)
        if platform not in ('android','ios'):Window.size=(440,800)
        self.folder=Path(self.user_data_dir)/'files';self.folder.mkdir(parents=True,exist_ok=True)
        self.monitor=PriceMonitor(JsonRepository(self.folder/'materials.json'))
        self.selected=next(iter(self.monitor.history),None)
        self.manager=ScreenManager(transition=NoTransition())
        for name,cls in [('materials',MaterialsScreen),('detail',DetailScreen),('history',HistoryScreen),('settings',SettingsScreen)]:
            self.manager.add_widget(cls(self,name=name))
        return self.manager

    def go(self,screen):
        """Перейти на указанный экран."""
        self.manager.current=screen

    def open_material(self,name):
        """Выбрать материал и открыть график."""
        self.selected=name;self.go('detail')

    def alert(self,name,price,limit):
        """Показать уведомление при достижении порога."""
        message('Порог достигнут',f'{name}\nЦена: {money(price)}\nПорог: {money(limit)}')

if __name__=='__main__':
    StroyCenyApp().run()
