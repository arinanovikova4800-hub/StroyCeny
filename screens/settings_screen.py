"""Установка индивидуального порога."""
from widgets.common import BaseScreen,button,label,field,message

class SettingsScreen(BaseScreen):
    """Настройки уведомлений выбранного материала."""
    def __init__(self,app,**kwargs):
        """Создать поле порога и действия."""
        super().__init__(app,'Настройки',back=True,**kwargs)
        self.name_label=label(height=60,size=20);self.body.add_widget(self.name_label)
        self.body.add_widget(label('Уведомление появится при достижении или превышении порога.',76))
        self.threshold=field('Порог, руб.');self.body.add_widget(self.threshold)
        self.body.add_widget(button('Сохранить порог',self.save));self.body.add_widget(button('Отключить порог',self.clear,True))
        self.body.add_widget(button('К графику',lambda *_:app.go('detail'),True))

    def on_pre_enter(self,*args):
        """Подставить текущий порог выбранного материала."""
        name=self.app.selected;self.name_label.text=name
        limit=self.app.monitor.thresholds.get(name);self.threshold.text=str(limit) if limit is not None else ''

    def save(self,*args):
        """Сохранить положительный порог и проверить его."""
        if not self.threshold.text.strip():message('Ошибка','Введите порог или нажмите «Отключить порог».');return
        if self.perform(lambda:self.app.monitor.set_threshold(self.app.selected,self.threshold.text)):
            self.app.go('detail')
            if self.app.monitor.threshold_reached(self.app.selected):
                self.app.alert(self.app.selected,self.app.monitor.history[self.app.selected][-1][1],self.app.monitor.thresholds[self.app.selected])
            else:message('Готово','Порог сохранён.')

    def clear(self,*args):
        """Отключить уведомление для материала."""
        if self.perform(lambda:self.app.monitor.set_threshold(self.app.selected,'')):self.app.go('detail');message('Готово','Порог отключён.')
