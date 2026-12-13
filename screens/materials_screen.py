"""Главный экран: список и добавление материалов."""
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivymd.uix.list import MDList
from widgets.common import BaseScreen, button, label, field, list_item
from model import money, trend as price_trend

class MaterialsScreen(BaseScreen):
    """Каталог материалов, переход в карточку и история."""
    def __init__(self,app,**kwargs):
        """Создать каталог и действия."""
        super().__init__(app,'СтройЦены',**kwargs)
        self.body.add_widget(label('Мониторинг строительных материалов',56,size=19))
        self.body.add_widget(label('Демонстрационные начальные цены. Новые цены вводятся вручную.',58))
        self.items=MDList(); self.body.add_widget(self.items)
        self.body.add_widget(button('+ Добавить материал', self.add_popup))
        self.body.add_widget(button('История и экспорт',lambda *_:app.go('history'),True))

    def on_pre_enter(self,*args):
        """Обновить список при входе на экран."""
        self.items.clear_widgets()
        for name, rows in self.app.monitor.history.items():
            trend,_=price_trend(rows)
            self.items.add_widget(list_item(name,money(rows[-1][1])+' | '+trend,lambda _,n=name:self.app.open_material(n)))

    def add_popup(self,*args):
        """Ввести название, единицу измерения и начальную стоимость."""
        body=BoxLayout(orientation='vertical',padding=dp(12),spacing=dp(8))
        name,unit,price=field('Название материала'),field('Единица (шт., т, мешок)'),field('Начальная цена, руб.')
        for w in (name,unit,price):body.add_widget(w)
        popup=Popup(title='Новый материал',content=body,size_hint=(.92,None),height=dp(360))
        def save(*_):
            if self.perform(lambda: self.app.open_material(self.app.monitor.add_material(name.text,unit.text,price.text))):popup.dismiss()
        body.add_widget(button('Добавить',save)); body.add_widget(button('Отмена',lambda *_:popup.dismiss(),True));popup.open()
