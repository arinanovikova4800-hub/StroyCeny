"""График, текущая цена и масштаб."""
from kivy.metrics import dp
from kivy.uix.slider import Slider
from model import money, trend as price_trend
from widgets.common import BaseScreen, button, label, field, message
from widgets.price_graph import PriceGraph

class DetailScreen(BaseScreen):
    """Карточка выбранного материала."""
    def __init__(self,app,**kwargs):
        """Создать форму цены, график и ползунок."""
        super().__init__(app,'Динамика цен',back=True,**kwargs)
        self.name_label=label(height=54,size=20);self.current=label(height=44,size=24);self.trend=label(height=38)
        for w in (self.name_label,self.current,self.trend): self.body.add_widget(w)
        self.graph=PriceGraph(size_hint_y=None,height=dp(220));self.body.add_widget(self.graph)
        self.zoom_label=label(height=32);self.body.add_widget(self.zoom_label)
        self.zoom=Slider(min=1,max=2,value=2,step=1,size_hint_y=None,height=dp(48));self.zoom.bind(value=self.update_graph);self.body.add_widget(self.zoom)
        self.price=field('Новая цена, руб.');self.body.add_widget(self.price)
        self.body.add_widget(button('Сохранить цену',self.save))
        self.limit=label(height=64);self.body.add_widget(self.limit)
        self.body.add_widget(button('Настроить уведомление',lambda *_:app.go('settings'),True))
        self.body.add_widget(button('История и экспорт',lambda *_:app.go('history'),True))

    def on_pre_enter(self,*args):
        """Обновить сведения выбранного материала."""
        self.price.text='';self.refresh()

    def refresh(self):
        """Обновить стоимость, тренд, график и порог."""
        name=self.app.selected; rows=self.app.monitor.history[name]
        self.name_label.text=name;self.current.text=money(rows[-1][1]);self.trend.text,self.trend.color=price_trend(rows)
        self.zoom.min=1 if len(rows)==1 else 2;self.zoom.max=max(2,len(rows));self.zoom.disabled=len(rows)<=2;self.zoom.value=len(rows);self.update_graph()
        limit=self.app.monitor.thresholds.get(name)
        self.limit.text='Порог: '+(money(limit) if limit else 'не установлен')+ ('\nВнимание: цена достигла порога!' if limit is not None and rows[-1][1]>=limit else '')

    def update_graph(self,*args):
        """Показать последние N записей в выбранном масштабе."""
        if not self.app.selected:return
        rows=self.app.monitor.history[self.app.selected];n=min(len(rows),max(1,int(self.zoom.value)))
        self.zoom_label.text=f'Масштаб: {n} из {len(rows)} записей';self.graph.set_data(rows[-n:])

    def save(self,*args):
        """Записать новую цену и показать результат."""
        if self.perform(lambda:self.app.monitor.add_price(self.app.selected,self.price.text)):
            self.price.text='';self.refresh()
            limit=self.app.monitor.thresholds.get(self.app.selected)
            if self.app.monitor.threshold_reached(self.app.selected):
                self.app.alert(self.app.selected,self.app.monitor.history[self.app.selected][-1][1],limit)
            else:message('Готово','Новая цена сохранена.')
