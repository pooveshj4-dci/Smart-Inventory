import mysql.connector
from config import DB_CONFIG

def get_db_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)

        if connection.is_connected():
            print("MySQL Database Connected Successfully!")

        return connection

    except mysql.connector.Error as error:
        print("Database Connection Error:", error)
        return None
    print("DB HOST:", DB_CONFIG["host"])
print("DB USER:", DB_CONFIG["user"])
print("DB NAME:", DB_CONFIG["database"])
print("PASSWORD LOADED:", bool(DB_CONFIG["password"]))
print("PASSWORD LENGTH:", len(DB_CONFIG["password"] or ""))