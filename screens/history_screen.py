"""История всех цен и экспорт CSV."""
from datetime import datetime
from kivymd.uix.list import MDList
from widgets.common import BaseScreen,button,label,list_item,message
from model import money

class HistoryScreen(BaseScreen):
    """Просмотр записей по всем материалам."""
    def __init__(self,app,**kwargs):
        """Создать список и кнопку экспорта."""
        super().__init__(app,'История цен',back=True,**kwargs)
        self.body.add_widget(button('Экспорт в CSV',self.export));self.body.add_widget(label('Последние записи сверху'))
        self.items=MDList();self.body.add_widget(self.items)

    def on_pre_enter(self,*args):
        """Показать все записи по убыванию даты."""
        self.items.clear_widgets()
        rows=[(d,n,p) for n,history in self.app.monitor.history.items() for d,p in history]
        for d,n,p in sorted(rows,reverse=True):
            self.items.add_widget(list_item(n,datetime.fromisoformat(d).strftime('%d.%m.%Y %H:%M')+' | '+money(p),lambda *_:None))

    def export(self,*args):
        """Сохранить CSV и сообщить путь."""
        path=self.app.folder/'export.csv'
        if self.perform(lambda:self.app.monitor.export(path)):message('Экспорт выполнен',str(path))
