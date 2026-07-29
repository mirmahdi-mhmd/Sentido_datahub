class Connection:

    def __init__(self,theme,username,password):
        self.conn = None
        self.is_dark = theme
        self.username = username
        self.password = password
        self.message = None

    def connect(self):
        import pyodbc
        try:
            conn_string = (f"Driver=SQL Server;"
            "Server=DESKTOP-AOHSA5I;"
            "Database=Sentido_datahub;"
            "Port=1434;"
            f"User ID={self.username};"
            f"Password={self.password};"
            )
            connection = pyodbc.connect(conn_string)
            self.conn = connection
            return connection

        except pyodbc.Error:
            return False
