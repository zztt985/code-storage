import sqlite3
import pickle
import hashlib
from datetime import datetime

DB_PATH = "face_db.sqlite"

class DBManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # 用户表
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                register_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
            # 人脸表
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
            conn.commit()

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def register_user(self, username, password):
        password_hash = self.hash_password(password)
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                               (username, password_hash))
                conn.commit()
                return True, "注册成功", cursor.lastrowid
        except sqlite3.IntegrityError:
            return False, "用户名已存在", None
        except Exception as e:
            return False, f"注册失败: {e}", None

    def login_user(self, username, password):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, password_hash FROM users WHERE username = ?", (username,))
                row = cursor.fetchone()
                if not row:
                    return False, "用户名不存在", None
                user_id, stored_hash = row
                if stored_hash == self.hash_password(password):
                    return True, "登录成功", user_id
                else:
                    return False, "密码错误", None
        except Exception as e:
            return False, f"登录失败: {e}", None

    def get_all_users(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, register_time FROM users ORDER BY id")
            return cursor.fetchall()

    def get_username_by_id(self, user_id):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT username FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            return row[0] if row else None

    def save_face_encoding(self, name, user_id, encoding):
        try:
            encoding_bin = pickle.dumps(encoding)
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO faces (name, user_id, encoding) VALUES (?, ?, ?)",
                               (name, user_id, encoding_bin))
                conn.commit()
                return True, "保存成功"
        except sqlite3.IntegrityError:
            return False, "该用户下该姓名已存在"
        except Exception as e:
            return False, f"保存失败: {e}"

    def get_faces_by_user(self, user_id):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, encoding, register_time FROM faces WHERE user_id = ?", (user_id,))
            rows = cursor.fetchall()
            result = []
            for fid, name, enc_blob, reg_time in rows:
                encoding = pickle.loads(enc_blob)
                result.append({'id': fid, 'name': name, 'encoding': encoding, 'register_time': reg_time})
            return result

    def delete_face_by_id(self, face_id):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM faces WHERE id = ?", (face_id,))
                conn.commit()
                return True, "删除成功"
        except Exception as e:
            return False, f"删除失败: {e}"

    def get_all_faces(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, user_id, encoding, register_time FROM faces ORDER BY register_time DESC")
            rows = cursor.fetchall()
            result = []
            for fid, name, user_id, enc_blob, reg_time in rows:
                encoding = pickle.loads(enc_blob)
                result.append({'id': fid, 'name': name, 'user_id': user_id,
                               'encoding': encoding, 'register_time': reg_time})
            return result
