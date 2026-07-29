from PySide6.QtCore import QObject, Signal

from View.MainElements.MessageDialog import MessageDialog
from View.Pages.Admin_Panel.Admin_Dialogs.UserRemoveDialog import UserRemoveDialog


class UserRemoveController(QObject):
    refresh_requested = Signal()

    def __init__(self, theme, model):
        super(UserRemoveController, self).__init__()
        self.message = None
        self.is_dark = theme
        self.model = model
        self.view = None
        self.setup_view()
        self.setup_signals()

        self.error = None

    def setup_view(self):
        names = self.model.fetch_distinct_values("Name")
        self.view = UserRemoveDialog(self.is_dark, names)

    def setup_signals(self):
        self.view.remove_requested.connect(self.remove_requested)
        self.view.close_requested.connect(self.view.close)
        self.view.name_changed.connect(self.add_comboboxes_items)

    def remove_requested(self):
        user_name = self.none_if_empty(self.view.user_name.currentText())
        user_username = self.none_if_empty(self.view.user_username.currentText())
        user_tel = self.none_if_empty(self.view.user_tel.currentText())

        result, success = self.model.remove(user_name, user_username, user_tel)
        self.message = MessageDialog(self.is_dark, result, success)
        self.message.show()

        self.refresh_requested.emit()

    def add_comboboxes_items(self, user_name: str):
        usernames, tels, gmails = self.model.fetch_comboboxes_items(user_name)
        self.view.add_comboboxes_items(usernames, tels)

    @staticmethod
    def none_if_empty(text):
        if type(text) == str:
            text = text.strip()
        return None if text == "" else text

