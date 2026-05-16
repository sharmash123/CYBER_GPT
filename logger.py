from datetime import datetime

def log_security_event(user_input, category="USER_PROMPT"):
    try:
        with open("security_log.txt", "a", encoding="utf-8") as file:
            file.write(f"""
[{datetime.now()}] 
Category : {category}
Content  : {user_input}
--------------------------
""")
            file.flush()
    except Exception as e:
        print(f"Logging Error: {e}")