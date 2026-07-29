from PySide6.QtCore import QObject, Signal

from View.MainElements.MessageDialog import MessageDialog
from View.Pages.Admin_Panel.Admin_Dialogs.UserEditDialog import UserEditDialog


class UserEditController(QObject):
    refresh_requested = Signal()

    def __init__(self, theme, row, model):
        super(UserEditController, self).__init__()
        self.message = None
        self.is_dark = theme
        self.current_row = row
        self.model = model
        self.view = None

        self.setup_view()
        self.setup_signals()

    def setup_view(self):
        self.view = UserEditDialog(self.is_dark, self.current_row)

    def setup_signals(self):
        self.view.edit_requested.connect(self.edit)
        self.view.close_requested.connect(self.view.close)

    def edit(self):
        new_data = [self.none_if_empty(self.view.user_name.text()),
                    self.none_if_empty(self.view.user_username.text()),
                    self.none_if_empty(self.view.user_password.text()),
                    self.none_if_empty(self.view.user_tel.text()),
                    self.none_if_empty(self.view.user_address.text())]

        result, success = self.model.edit_data(self.current_row, new_data)
        self.message = MessageDialog(self.is_dark, result, success)
        self.message.show()

        self.refresh_requested.emit()

    @staticmethod
    def none_if_empty(text):
        if type(text) == str:
            text = text.strip()
        return None if text == "" else text
