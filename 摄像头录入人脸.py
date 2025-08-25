from PyQt5.QtWidgets import QWidget, QLabel
from PyQt5.QtGui import QImage, QPixmap
import cv2


class RecognitionWindow(QWidget):
    def __init__(self, face_manager):
        super().__init__()
        self.face_manager = face_manager
        self.setWindowTitle("实时识别")
        self.setGeometry(800, 300, 800, 600)

        self.video_label = QLabel(self)
        self.video_label.setGeometry(0, 0, 800, 600)

        self.cap = cv2.VideoCapture(0)
        self.timer = self.startTimer(30)  # 30ms更新一帧

    def timerEvent(self, event):
        ret, frame = self.cap.read()
        if ret:
            # 识别人脸
            results = self.face_manager.recognize_face(frame)

            # 绘制结果
            for name, (top, right, bottom, left) in results:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.putText(
                    frame, name, (left + 6, bottom - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2
                )

            # 显示画面
            rgb_img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_img.shape
            q_img = QImage(rgb_img.data, w, h, QImage.Format_RGB888)
            self.video_label.setPixmap(QPixmap.fromImage(q_img))

    def closeEvent(self, event):
        self.cap.release()
        super().closeEvent(event)