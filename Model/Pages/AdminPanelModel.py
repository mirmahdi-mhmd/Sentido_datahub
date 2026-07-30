from pyodbc import Error


class AdminPanelModel:
    def __init__(self,connection):
        self.conn = connection

    def fetch_all_data(self):
        cursor = self.conn.cursor()
        cursor.execute("""USE Sentido_datahub""")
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
        cursor.execute("""USE Sentido_datahub""")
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
        cursor.execute("""USE Sentido_datahub""")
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
                if self.validate_username(user_username):
                    cursor.execute(f"""USE Sentido_datahub;""")
                    cursor.execute("""
                    INSERT INTO tbl_User
                    (Name, Username, Tel, gmail)
                    VALUES (?, ?, ?, ?);
                    """, (user_name, user_username, user_tel, user_gmail))

                    cursor.execute(f"""USE master""")
                    cursor.execute(f"""CREATE LOGIN [{user_username}] WITH PASSWORD = '{user_password}', CHECK_POLICY = OFF""")
                    cursor.execute(f"""USE Sentido_datahub;""")
                    cursor.execute(f"""CREATE USER [{user_username}] FOR LOGIN [{user_username}]""")
                    cursor.execute(f"""USE Sentido_datahub;""")
                    cursor.execute(f"""ALTER ROLE app_user_role ADD MEMBER [{user_username}]""")

                    self.conn.commit()
                    return "Insert successful", 1
                else:
                    self.conn.rollback()
                    return "Username must be 8-12 characters, start with a letter, and contain only letters, digits, or underscores",0
            else:
                self.conn.rollback()
                return "Password must include at least 3 of: uppercase, lowercase, digit, symbol",0

        except Error:
            self.conn.rollback()
            return "Error",0

        finally:
            cursor.close()

    def remove(self, user_name, user_username, user_tel):
        cursor = self.conn.cursor()
        try:
            cursor.execute(f"""USE Sentido_datahub;""")
            cursor.execute("""
            DELETE FROM tbl_User
            WHERE Name=?
            AND Username=?
            AND Tel=?;
            """,(user_name, user_username, user_tel))

            if cursor.rowcount == 0:
                return "No User found",0
            cursor.execute(f"""USE Sentido_datahub""")
            cursor.execute(f"""DROP USER [{user_username}]""")
            cursor.execute(f"""USE master""")
            cursor.execute(f"""DROP LOGIN [{user_username}]""")
            cursor.execute(f"""USE Sentido_datahub""")
            cursor.execute(f"""ALTER ROLE app_user_role DROP MEMBER [{user_username}]""")

            self.conn.commit()
            return "Remove successful",1

        except Error:
            self.conn.rollback()
            return "Error", 0

        finally:
            cursor.close()

    def adv_search(self,user_name,user_username, user_tel, user_gmail):
        cursor = self.conn.cursor()

        command_list = [["Name=?", user_name],["Username=?", user_username],["Tel=?", user_tel],["Gmail=?", user_gmail]]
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

        cursor.execute(f"""USE Sentido_datahub;""")
        cursor.execute(conditions_string,value_list)
        result = cursor.fetchall()

        cursor.close()
        return result

    def fetch_comboboxes_items(self,user_name):
        cursor = self.conn.cursor()
        cursor.execute("""USE Sentido_datahub""")
        cursor.execute("""
        SELECT DISTINCT
        Username,Tel,gmail
        FROM tbl_User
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
            cursor.execute(f"""USE Sentido_datahub;""")
            cursor.execute("""
            UPDATE tbl_User
            SET Name=?,Username=?,Tel=?,Gmail=?
            WHERE Name=?
            AND Username=?
            AND Tel=?
            AND Gmail=?
            """,
            (new_row[0],new_row[1],new_row[3],new_row[4],
            current_row[0],current_row[1],current_row[2],current_row[3]))

            if new_row[2] is not None:
                if self.validate_password(new_row[2]):
                    cursor.execute("""USE master""")
                    cursor.execute(f"""ALTER LOGIN [{current_row[1]}] WITH PASSWORD = '{new_row[2]}'""")
                else:
                    self.conn.rollback()
                    return "Password must include at least 3 of: uppercase, lowercase, digit, symbol", 0

            if new_row[1] != current_row[1]:
                if self.validate_username(new_row[1]):
                    cursor.execute("""USE master""")
                    cursor.execute(f"""ALTER LOGIN [{current_row[1]}] WITH NAME = [{new_row[1]}]""")
                    cursor.execute("""USE Sentido_datahub""")
                    cursor.execute(f"""ALTER USER [{current_row[1]}] WITH NAME = [{new_row[1]}]""")
                else:
                    self.conn.rollback()
                    return "Username must be 8-12 characters, start with a letter, and contain only letters, digits, or underscores",0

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
            return False
        categories = 0
        if any(c.isupper() for c in password): categories += 1
        if any(c.islower() for c in password): categories += 1
        if any(c.isdigit() for c in password): categories += 1
        if any(not c.isalnum() for c in password): categories += 1
        if categories < 3:
            return False
        return True

    @staticmethod
    def validate_username(username):
        if not (8 <= len(username) <= 12):
            return False
        if not username[0].isalpha():
            return False
        if not all(c.isalnum() or c == '_' for c in username):
            return False
        return True