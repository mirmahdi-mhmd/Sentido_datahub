from View.Authentication.LoginView import LoginView
from View.Authentication.AdminPanelAccessView import AdminPanelAccessView
from View.MainElements.MessageDialog import MessageDialog

from Model.Connection import Connection
from Controller.ThemeChecker import is_system_dark_theme

from Controller.MainController import MainController
from Controller.Pages.Admin_Controller.AdminPanelController import AdminPanelController


class LoginController:
    def __init__(self):
        self.is_dark = is_system_dark_theme()
        self.view = LoginView(self.is_dark)
        self.conn = None
        self.controller = None
        self.message = None
        self.setup_signals()

    def setup_signals(self):
        self.view.login_signal.connect(self.user_login)
        self.view.admin_panel_signal.connect(self.open_admin_login)

    def open_admin_login(self):
        self.view.close()
        self.view = AdminPanelAccessView(self.is_dark)
        self.view.show()
        self.view.admin_login_signal.connect(self.admin_login)

    def user_login(self):
        username = self.view.username.text()
        password = self.view.password.text()
        self.conn = Connection(self.is_dark, username, password).connect()
        if self.conn is False:
            self.message = MessageDialog(self.is_dark,"invalid username or password", 0)
            self.message.show()
        else:
            self.controller = MainController(self.is_dark, self.conn)
            self.controller.view.show()
            self.view.close()

    def admin_login(self):
        username = self.view.username.text()
        password = self.view.password.text()
        self.conn = Connection(self.is_dark, username, password).connect()
        if self.conn is False:
            self.message = MessageDialog(self.is_dark, "invalid username or password", 0)
            self.message.show()
        else:
            self.controller = AdminPanelController(self.is_dark, self.conn)
            self.controller.view.show()
            self.view.close()
