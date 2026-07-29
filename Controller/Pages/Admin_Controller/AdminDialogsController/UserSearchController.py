from View.Pages.Admin_Panel.Admin_Dialogs.UserSearchDialog import UserSearchDialog
from Controller.Pages.Admin_Controller.AdminDialogsController.UserEditController import UserEditController


class UserSearchController:

    def __init__(self,theme,model):

        self.is_dark = theme
        self.model = model
        self.view = None
        self.headers = ["Name","Username","Tel","Gmail"]
        self.edit_dialog = None

        self.setup_view()
        self.setup_signals()

    def setup_view(self):
        names = self.model.fetch_distinct_values("Name")
        usernames = self.model.fetch_distinct_values("Username")
        tels = self.model.fetch_distinct_values("Tel")
        gmails = self.model.fetch_distinct_values("Gmail")
        self.view = UserSearchDialog(self.is_dark, names,usernames,tels,gmails,self.headers, None)

    def setup_signals(self):
        self.view.adv_search_requested.connect(self.adv_search_requested)
        self.view.close_requested.connect(self.view.close)
        self.view.name_changed.connect(self.add_comboboxes_items)
        self.view.tableview.row_selected.connect(self.edit_requested)

    def adv_search_requested(self):
        user_name = self.none_if_empty(self.view.user_name.currentText())
        user_username = self.none_if_empty(self.view.user_username.currentText())
        user_tel = self.none_if_empty(self.view.user_tel.currentText())
        user_gmail = self.none_if_empty(self.view.user_tel.currentText())
        if user_name is None and user_tel is None and user_username is None and user_gmail is None:
            return
        else:
            result = self.model.adv_search(user_name,user_tel,user_username)
            self.view.tableview.update_data(result)

    def edit_requested(self, data):
        self.edit_dialog = UserEditController(self.is_dark,data,self.model)
        self.edit_dialog.view.show()
        self.edit_dialog.view.edit_button.clicked.connect(self.adv_search_requested)

    def add_comboboxes_items(self, user_name: str):
        usernames, tels, gmails = self.model.fetch_comboboxes_items(user_name)
        self.view.add_comboboxes_items(usernames, tels, gmails)

    @staticmethod
    def none_if_empty(text):
        if type(text) == str:
            text = text.strip()
        return None if text == "" else text

