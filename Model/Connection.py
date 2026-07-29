from View.MainElements.MessageDialog import MessageDialog
import pyodbc


class Connection:

    def __init__(self,theme,username,password):
        self.is_dark = theme
        self.username = username
        self.password = password
        self.message = None

    def connect(self):
        try:
            conn_string = (f"Driver=SQL Server;"
            "Server=DESKTOP-AOHSA5I;"
            "Database=Sentido_datahub;"
            "Port=1434;"
            f"User ID={self.username};"
            f"Password={self.password};"
            )
            connection = pyodbc.connect(conn_string)
            return connection

        except pyodbc.Error:
            self.message = MessageDialog(self.is_dark,"invalid username or password",0)
            self.message.show()
