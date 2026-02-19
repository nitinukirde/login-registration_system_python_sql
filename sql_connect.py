import mysql.connector
from mysql.connector import Error

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="1111",
        database="ethans",
        auth_plugin='mysql_native_password'
    )

    if conn.is_connected():
        print("✅ Successfully connected to the database")

    cur = conn.cursor()

    # Create tables
    cur.execute("""
        CREATE TABLE IF NOT EXISTS login(
            user_id INT PRIMARY KEY,
            username VARCHAR(15) UNIQUE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS log(
            user_id INT PRIMARY KEY,
            password VARCHAR(50),
            FOREIGN KEY (user_id) REFERENCES login(user_id)
        )
    """)

    conn.commit()

    # -----------------------------
    # Function 1: Register User
    # -----------------------------
    def register_user():
        user_id = int(input("Enter ID: "))
        username = input("Enter username: ")

        if len(username) < 5:
            print("❌ Username must be at least 5 characters.")
            return None

        cur.execute("SELECT * FROM login WHERE username = %s", (username,))
        if cur.fetchone():
            print("❌ Username already exists.")
            return None
        if user_id <= 0:
            print(" Id must be a positive integer.")
        cur.execute(
            "INSERT INTO login (user_id, username) VALUES (%s, %s)",
            (user_id, username)
        )
        conn.commit()
        print("✅ Username registered successfully.")
        return user_id


    # -----------------------------
    # Function 2: Set Password
    # -----------------------------
    def set_password(user_id):
        password = input("Enter your password: ")

        if len(password) < 8:
            print("❌ Password must be at least 8 characters.")
            return
        if not any(c.isupper() for c in password):
            print("❌ Must contain at least one uppercase letter.")
            return
        if not any(c.islower() for c in password):
            print("❌ Must contain at least one lowercase letter.")
            return
        if not any(c.isdigit() for c in password):
            print("❌ Must contain at least one number.")
            return

        repassword = input("Re-enter password: ")

        if password != repassword:
            print("❌ Passwords do not match.")
            return

        cur.execute(
            "INSERT INTO log (user_id, password) VALUES (%s, %s)",
            (user_id, password)
        )
        conn.commit()
        print("✅ Password saved successfully!")


    # -----------------------------
    # Function 3: Login
    # -----------------------------
    def login_page():
        username = input("Enter username: ")
        password = input("Enter password: ")

        # Check username
        cur.execute("SELECT user_id FROM login WHERE username = %s", (username,))
        user = cur.fetchone()

        if user is None:
            print("❌ Username not found.")
            return

        user_id = user[0]

        # Check password
        cur.execute("SELECT password FROM log WHERE user_id = %s", (user_id,))
        stored_password = cur.fetchone()

        if stored_password is None:
            print("❌ No password set for this account.")
            return

        if stored_password[0] == password:
            print("✅ Login successful! Welcome,", username)
        else:
            print("❌ Incorrect password.")


    # -----------------------------
    # Function 4: Show All Users (Inner Join)
    # -----------------------------
    def inner_join():
        query = """
            SELECT login.user_id, login.username, log.password
            FROM login
            INNER JOIN log ON login.user_id = log.user_id
        """
        cur.execute(query)
        result = cur.fetchall()

        print("\n--- Registered Users ---")
        for row in result:
            print(row)


    # -----------------------------
    # Main Menu
    # -----------------------------
    while True:
        print("\n1. Register")
        print("2. Login")
        print("3. Show Users")
        print("4. Exit")

        choice = input("Choose option: ")

        if choice == "1":
            uid = register_user()
            if uid:
                set_password(uid)

        elif choice == "2":
            login_page()

        elif choice == "3":
            inner_join()

        elif choice == "4":
            print("👋 Exiting program.")
            break

        else:
            print("❌ Invalid choice.")


except Error as e:
    print("❌ Error while connecting to MySQL:", e)

finally:
    if 'conn' in locals() and conn.is_connected():
        cur.close()
        conn.close()
        print("🔒 MySQL connection closed.")
