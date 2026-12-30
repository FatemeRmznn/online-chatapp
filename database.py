import pyodbc


def create_connection():
    try:
        return pyodbc.connect(
            'DRIVER={SQL Server};'
            'SERVER=LAPTOP-D5JS7NNP;'
            'DATABASE=ChatApp;'
            'Trusted_Connection=yes;')
    except pyodbc.Error as e:
        print(f"Error connecting to database: {e}")
        return None


def authenticate_user(username, password):
    with create_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM Users WHERE Username = ? AND Password = ?", (username, password))
            user = cursor.fetchone()
            return user.Username if user else None
        except pyodbc.Error as e:
            print(f"An error occurred: {str(e)}")
            return None


def create_user(username, password):
    with create_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM Users WHERE Username = ?", (username,))
            if cursor.fetchone():
                return False, "Username already exists"
            cursor.execute("INSERT INTO Users (Username, Password) VALUES (?, ?)", (username, password))
            conn.commit()
            return True, "User created successfully"
        except pyodbc.Error as e:
            conn.rollback()
            print(f"An error occurred: {str(e)}")
            return False, f"An error occurred: {str(e)}"


def get_other_users(current_user):
    with create_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT Username FROM Users WHERE Username != ?", (current_user,))
            return [row.Username for row in cursor.fetchall()]
        except pyodbc.Error as e:
            print(f"An error occurred: {str(e)}")
            return []


def get_user_id(username):
    conn = create_connection()
    if conn is None:
        return None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT UserID FROM Users WHERE Username = ?", (username,))
        result = cursor.fetchone()
        return result.UserID if result else None
    except pyodbc.Error as e:
        print(f"An error occurred: {str(e)}")
        return None
    finally:
        if conn:
            conn.close()


def send_message(sender_username, receiver_username, message):
    sender_id = get_user_id(sender_username)
    receiver_id = get_user_id(receiver_username)
    if sender_id is None or receiver_id is None:
        return False

    with create_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO Messages (SenderID, ReceiverID, Content) VALUES (?, ?, ?)",
                           (sender_id, receiver_id, message))
            conn.commit()
            return True
        except pyodbc.Error as e:
            conn.rollback()
            print(f"An error occurred while sending message: {str(e)}")
            return False


def load_chat_history(user1_username, user2_username):
    user1_id = get_user_id(user1_username)
    user2_id = get_user_id(user2_username)
    if user1_id is None or user2_id is None:
        return []

    with create_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT u.Username AS SenderUsername, m.Content, m.Timestamp 
                FROM Messages m
                JOIN Users u ON m.SenderID = u.UserID
                WHERE (m.SenderID = ? AND m.ReceiverID = ?) OR (m.SenderID = ? AND m.ReceiverID = ?)
                ORDER BY m.Timestamp
            """, (user1_id, user2_id, user2_id, user1_id))
            return cursor.fetchall()
        except pyodbc.Error as e:
            print(f"An error occurred while loading chat history: {str(e)}")
            return []


def update_user_online_status(username, is_online):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE Users SET IsOnline = ? WHERE Username = ?", (1 if is_online else 0, username))
    conn.commit()
    print(f"Updated {username} online status to {is_online}")  # Debug print
    conn.close()