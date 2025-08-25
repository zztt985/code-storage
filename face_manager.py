# face_manager.py 优化识别速度
import cv2
import face_recognition
import pickle
import sqlite3
from datetime import datetime
import numpy as np


class FaceManager:
    def __init__(self, db_path="face_db.sqlite", user_id=None):
        self.db_path = db_path
        self.user_id = user_id  # 当前登录用户ID
        self.known_encodings = []
        self.known_names = []
        self.load_encodings()  # 初始化时加载当前用户的人脸数据

    def load_encodings(self):
        """从数据库加载人脸编码，优先加载当前用户的"""
        # 清空现有数据
        self.known_encodings.clear()
        self.known_names.clear()

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        if self.user_id:
            cursor.execute("SELECT name, encoding FROM faces WHERE user_id = ?", (self.user_id,))
        else:
            cursor.execute("SELECT name, encoding FROM faces")

        for name, enc_bin in cursor.fetchall():
            self.known_encodings.append(pickle.loads(enc_bin))
            self.known_names.append(name)
        conn.close()
        print(f"已加载 {len(self.known_names)} 个人脸数据 (用户ID: {self.user_id})")

    def register_face(self, name: str, frame: bytes):
        """注册新人脸到数据库，关联当前用户"""
        if not self.user_id:
            return False, "未登录，无法注册人脸"

        # 转换图像格式
        img_np = cv2.imdecode(np.frombuffer(frame, np.uint8), cv2.IMREAD_COLOR)
        rgb_img = cv2.cvtColor(img_np, cv2.COLOR_BGR2RGB)

        # 快速检测人脸（使用hog模型加速）
        face_locs = face_recognition.face_locations(rgb_img, model="hog")
        if not face_locs:
            return False, "未检测到人脸"

        # 只取第一个检测到的人脸
        encoding = face_recognition.face_encodings(rgb_img, face_locs, num_jitters=1)[0]

        # 保存到数据库
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO faces (name, user_id, encoding, register_time) VALUES (?, ?, ?, ?)",
                (name, self.user_id, pickle.dumps(encoding), datetime.now())
            )
            conn.commit()
            conn.close()

            # 更新内存数据
            self.known_encodings.append(encoding)
            self.known_names.append(name)
            return True, "注册成功"
        except sqlite3.IntegrityError:
            return False, "当前用户下该姓名已存在"
        except Exception as e:
            return False, f"注册失败: {str(e)}"

    def recognize_face(self, frame):
        """优化实时识别速度"""
        # 缩小图像（0.33倍比0.25倍处理更快，同时保持一定精度）
        small_frame = cv2.resize(frame, (0, 0), fx=0.33, fy=0.33)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # 使用hog模型加速人脸检测（CPU友好）
        face_locs = face_recognition.face_locations(rgb_small_frame, model="hog")
        if not face_locs:
            return []

        # 减少编码计算量
        face_encs = face_recognition.face_encodings(rgb_small_frame, face_locs, num_jitters=1)

        results = []
        for (top, right, bottom, left), enc in zip(face_locs, face_encs):
            # 还原坐标到原图尺寸
            top = int(top / 0.33)
            right = int(right / 0.33)
            bottom = int(bottom / 0.33)
            left = int(left / 0.33)

            # 比对特征值（如果没有已知人脸直接返回未知）
            if not self.known_encodings:
                results.append(("未识别", (top, right, bottom, left)))
                continue

            # 优化比对逻辑
            matches = face_recognition.compare_faces(self.known_encodings, enc, tolerance=0.6)
            name = "未识别"

            # 只取最佳匹配
            face_distances = face_recognition.face_distance(self.known_encodings, enc)
            best_idx = np.argmin(face_distances)
            if matches[best_idx]:
                name = self.known_names[best_idx]

            results.append((name, (top, right, bottom, left)))
        return results