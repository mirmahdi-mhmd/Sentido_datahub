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
            conn_string = (
            "Driver={ODBC Driver 17 for SQL Server};"
            "Server=DESKTOP-AOHSA5I,1433;"
            "Database=Sentido_datahub;"
            f"UID={self.username};"
            f"PWD={self.password};"
            "TrustServerCertificate=yes;"
            )
            connection = pyodbc.connect(conn_string)
            self.conn = connection
            return connection
        except pyodbc.Error:
            return False

