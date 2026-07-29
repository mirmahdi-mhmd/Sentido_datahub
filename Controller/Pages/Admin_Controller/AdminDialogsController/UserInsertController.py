from PySide6.QtCore import QObject, Signal

from View.MainElements.MessageDialog import MessageDialog
from View.Pages.Admin_Panel.Admin_Dialogs.UserInsertDialog import UserInsertDialog


class UserInsertController(QObject):
    refresh_requested = Signal()

    def __init__(self,theme,model):
        super(UserInsertController,self).__init__()
        self.message = None
        self.is_dark = theme
        self.model = model
        self.view = None
        self.setup_view()
        self.setup_signals()

    def setup_view(self):
        self.view = UserInsertDialog(self.is_dark)

    def setup_signals(self):
        self.view.insert_requested.connect(self.insert_requested)
        self.view.close_requested.connect(self.view.close)

    def insert_requested(self):
        user_name = self.none_if_empty(self.view.user_name.text())
        user_username = self.none_if_empty(self.view.user_username.text())
        user_password = self.none_if_empty(self.view.user_password.text())
        user_tel = self.none_if_empty(self.view.user_tel.text())
        user_gmail = self.none_if_empty(self.view.user_gmail.text())

        if user_name is None or user_username is None or user_password is None or user_tel is None or user_gmail is None:
            self.message = MessageDialog(self.is_dark, "Please fill the required fields", 0)
            self.message.show()
            return

        result,success = self.model.insert(user_name,user_username,user_password,user_tel,user_gmail)
        self.message = MessageDialog(self.is_dark, result,success)
        self.message.show()

        self.refresh_requested.emit()

    @staticmethod
    def none_if_empty(text):
        if type(text) == str:
            text = text.strip()
        return None if text == "" else text

