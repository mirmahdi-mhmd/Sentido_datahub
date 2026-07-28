from pyodbc import Error

from Model.Connection import Connection


class AdminPanelModel:
    def __init__(self):
        self.conn = Connection.connect()

    def fetch_all_data(self):
        cursor = self.conn.cursor()
        cursor.execute("""
        SELECT Name,Username,Tel,gmail
        FROM tbl_User
        ORDER BY Name
        """)
        result = cursor.fetchall()

        cursor.close()
        return list(result)

    def fetch_distinct_values(self,column_name):
        cursor = self.conn.cursor()

        cursor.execute(f"""
        SELECT DISTINCT {column_name} 
        FROM tbl_User
        """)
        list_distinct = cursor.fetchall()
        result = [i[0] for i in list_distinct]

        cursor.close()
        return result

    def search(self,user_name):
        cursor = self.conn.cursor()
        cursor.execute("""
        SELECT Name,Username,Tel,gmail
        FROM tbl_User
        WHERE Name=?
        """,(user_name,))
        result = cursor.fetchall()

        cursor.close()
        return result

    def insert(self, user_name, user_username, user_password, user_tel, user_gmail):
        cursor = self.conn.cursor()

        try:
            if self.validate_password(user_password):
                cursor.execute("""
                INSERT INTO tbl_User
                (Name,Username,Tel,gmail)
                VALUES (?,?,?,?);
                """,(user_name, user_username, user_tel, user_gmail))

                cursor.execute(f"""CREATE LOGIN {user_username} WITH PASSWORD = '{user_password}', CHECK_POLICY = OFF""")
                cursor.execute(f"""CREATE USER {user_username} FOR LOGIN {user_username}""")
                cursor.execute(f"""ALTER ROLE app_user_role ADD MEMBER {user_username} """)

                self.conn.commit()
                return "Insert successful",1
            else:
                return "Password must include at least 3 of: uppercase, lowercase, digit, symbol",0

        except Error:
            self.conn.rollback()
            return "Error",0

        finally:
            cursor.close()

    def remove(self, user_name, user_username, user_tel):
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
            DELETE FROM tbl_User
            WHERE Name=?
            AND Username=?
            AND Tel=?;
            """,(user_name, user_username, user_tel))

            if cursor.rowcount == 0:
                return "No User found",0

            cursor.execute(f"""ALTER ROLE app_user_role DROP MEMBER {user_username}""")
            cursor.execute(f"""DROP USER {user_username}""")
            cursor.execute(f"""DROP LOGIN {user_username}""")
            self.conn.commit()
            return "Remove successful",1

        except Error:
            self.conn.rollback()
            return "Error", 0

        finally:
            cursor.close()

    def adv_search(self,user_name,user_username, user_tel, user_gmail):
        cursor = self.conn.cursor()

        command_list = [["Name=?", user_name],["Username=?", user_username],["Tel=?", user_tel],["City=?", user_gmail]]
        value_list = []
        conditions_string = """
        SELECT Name,Username,Tel,gmail
        FROM tbl_User
        WHERE 1=1
        """
        for condition, value in command_list:
            if value is not None:
                conditions_string += f" AND {condition} "
                value_list.append(value)

        cursor.execute(conditions_string,value_list)
        result = cursor.fetchall()

        cursor.close()
        return result

    def fetch_comboboxes_items(self,user_name):
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT DISTINCT
        Username,Tel,gmail
        FROM tbl_Customer
        WHERE Name = ?
        """,(user_name,))

        rows = cursor.fetchall()
        cursor.close()

        return (sorted(list(set([i[0] for i in rows if i[0] is not None]))),
                sorted(list(set([i[1] for i in rows if i[1] is not None]))),
                sorted(list(set([i[2] for i in rows if i[2] is not None]))))

    def edit_data(self,current_row,new_row):
        cursor = self.conn.cursor()

        try:
            cursor.execute("""
            UPDATE tbl_Customer
            SET Name=?,Tel=?,City=?,Address=?,Comment=?
            WHERE Name=?
            AND Tel=?
            AND City=?
            AND Address=?
            """,
            (new_row[0],new_row[1],new_row[2],new_row[3],new_row[4],
            current_row[0],current_row[1],current_row[2],current_row[3]))

            self.conn.commit()
            return "Edit successful",1

        except Error:
            self.conn.rollback()
            return "Error",0

        finally:
            cursor.close()

    @staticmethod
    def validate_password(password):
        if len(password) < 8:
            return False, "Password must be at least 8 characters"
        categories = 0
        if any(c.isupper() for c in password): categories += 1
        if any(c.islower() for c in password): categories += 1
        if any(c.isdigit() for c in password): categories += 1
        if any(not c.isalnum() for c in password): categories += 1
        if categories < 3:
            return False
        return True