"""Общие виджеты и совместимость KivyMD 1.x/2.x."""
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.screenmanager import Screen
from kivymd.uix.list import MDList
try:
    from kivymd.uix.appbar import MDTopAppBar, MDTopAppBarTitle
    from kivymd.uix.list import MDListItem, MDListItemHeadlineText, MDListItemSupportingText
    MODERN = True
except ImportError:
    from kivymd.uix.toolbar import MDTopAppBar
    from kivymd.uix.list import TwoLineListItem
    MODERN = False

TEAL = (.12,.32,.32,1)
INK = (.13,.19,.22,1)


def toolbar(title):
    """Создать верхнюю панель для установленной версии KivyMD."""
    if MODERN:
        bar = MDTopAppBar(type='small')
        bar.add_widget(MDTopAppBarTitle(text=title))
        return bar
    return MDTopAppBar(title=title, md_bg_color=TEAL)


def button(text, callback, secondary=False):
    """Кнопка высотой не менее 48 dp."""
    b = Button(text=text, font_size=sp(16), size_hint_y=None, height=dp(48),
               background_normal='', background_color=(.86,.91,.90,1) if secondary else TEAL,
               color=INK if secondary else (1,1,1,1))
    b.bind(on_release=callback)
    b.bind(size=lambda w,s: setattr(w,'text_size',(s[0]-dp(12),s[1])))
    b.halign='center'; b.valign='middle'
    return b


def label(text='', height=42, color=INK, size=16):
    """Читаемая подпись с переносом текста."""
    w=Label(text=text, color=color, font_size=sp(size), size_hint_y=None,
            height=dp(height), halign='left', valign='middle')
    w.bind(size=lambda x,s: setattr(x,'text_size',s))
    return w


def field(hint, text=''):
    """Однострочное поле для ввода."""
    return TextInput(hint_text=hint, text=text, multiline=False, font_size=sp(16),
                     size_hint_y=None, height=dp(48), padding=[dp(10),dp(12)])


def list_item(title, subtitle, callback):
    """Кликабельная строка MDList."""
    if MODERN:
        item = MDListItem(MDListItemHeadlineText(text=title), MDListItemSupportingText(text=subtitle))
    else:
        item = TwoLineListItem(text=title, secondary_text=subtitle)
    item.bind(on_release=callback)
    return item


def message(title, text):
    """Всплывающее окно результата или ошибки."""
    body=BoxLayout(orientation='vertical',padding=dp(12),spacing=dp(10))
    msg=Label(text=text,font_size=sp(15),halign='center',valign='middle')
    msg.bind(size=lambda w,s:setattr(w,'text_size',s))
    body.add_widget(msg)
    p=Popup(title=title,content=body,size_hint=(.9,None),height=dp(280))
    body.add_widget(button('Закрыть',lambda *_:p.dismiss()))
    p.open()


class BaseScreen(Screen):
    """Общий макет экрана с прокруткой и постоянной панелью."""
    def __init__(self, app, title, back=False, **kwargs):
        """Создать верхнюю панель, прокручиваемое содержимое и кнопку назад."""
        super().__init__(**kwargs); self.app=app
        root=BoxLayout(orientation='vertical')
        root.add_widget(toolbar(title))
        scroll=ScrollView(do_scroll_x=False)
        self.body=BoxLayout(orientation='vertical',spacing=dp(10),padding=dp(16),size_hint_y=None)
        self.body.bind(minimum_height=self.body.setter('height'))
        scroll.add_widget(self.body); root.add_widget(scroll)
        if back: root.add_widget(button('Назад',lambda *_:app.go('materials'),True))
        self.add_widget(root)

    def perform(self, action):
        """Обработать ошибку ввода или записи без закрытия приложения."""
        try:
            action(); return True
        except (ValueError,OSError) as exc:
            message('Ошибка',str(exc)); return False
