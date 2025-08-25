import sqlite3
import pickle
import hashlib  # 用于密码加密


def init_db(db_path="face_db.sqlite"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(faces)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'user_id' not in columns:
        cursor.execute("DROP TABLE IF EXISTS faces")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS faces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            encoding BLOB NOT NULL,
            register_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id),
            UNIQUE(name, user_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            register_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def save_face(name, user_id, encoding):
    """存储人脸编码到数据库，关联用户ID"""
    conn = sqlite3.connect("face_db.sqlite")
    cursor = conn.cursor()
    try:
        encoding_bin = pickle.dumps(encoding)
        cursor.execute(
            "INSERT INTO faces (name, user_id, encoding) VALUES (?, ?, ?)",
            (name, user_id, encoding_bin)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # 同一用户下姓名重复
    finally:
        conn.close()

def load_faces(user_id=None):
    """加载人脸数据，可指定用户ID"""
    conn = sqlite3.connect("face_db.sqlite")
    cursor = conn.cursor()
    if user_id:
        cursor.execute("SELECT name, encoding FROM faces WHERE user_id = ?", (user_id,))
    else:
        cursor.execute("SELECT name, encoding FROM faces")
    face_data = {}
    for name, enc_bin in cursor.fetchall():
        face_data[name] = pickle.loads(enc_bin)
    conn.close()
    return face_data

# 用户认证相关函数
def hash_password(password):
    """对密码进行哈希处理"""
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    """注册新用户"""
    conn = sqlite3.connect("face_db.sqlite")
    cursor = conn.cursor()
    try:
        password_hash = hash_password(password)
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )
        conn.commit()
        user_id = cursor.lastrowid  # 获取新注册用户ID
        return True, "注册成功", user_id
    except sqlite3.IntegrityError:
        return False, "用户名已存在", None
    except Exception as e:
        return False, f"注册失败: {str(e)}", None
    finally:
        conn.close()

def login_user(username, password):
    """用户登录验证，返回用户ID"""
    conn = sqlite3.connect("face_db.sqlite")
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, password_hash FROM users WHERE username = ?",
            (username,)
        )
        result = cursor.fetchone()
        if result:
            user_id, password_hash = result
            if password_hash == hash_password(password):
                return True, "登录成功", user_id
            else:
                return False, "密码错误", None
        else:
            return False, "用户名不存在", None
    except Exception as e:
        return False, f"登录失败: {str(e)}", None
    finally:
        conn.close()

def get_username_by_id(user_id):
    """通过用户ID获取用户名"""
    conn = sqlite3.connect("face_db.sqlite")
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT username FROM users WHERE id = ?", (user_id,))
        result = cursor.fetchone()
        return result[0] if result else "未知用户"
    finally:
        conn.close()