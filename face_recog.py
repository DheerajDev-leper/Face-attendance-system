from tkinter import *
from PIL import Image, ImageTk
from tkinter import messagebox
import mysql.connector
import cv2
import os
from datetime import datetime
import threading
import csv
from config import get_db_connection, resource_path


class face_recog:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition Attendance System")

        # ===== Thread control =====
        self.running = False
        self.threshold = 75
        self.attendance_lock = threading.Lock()

        # ===== Title =====
        Label(
            self.root, text="FACE RECOGNITION",
            font=("times new roman", 35, "bold"),
            bg="white", fg="blue"
        ).place(x=0, y=0, width=1530, height=45)

        # ===== Images =====
        left_img = Image.open(resource_path("logos", "detector.png")).resize((650, 750), Image.Resampling.LANCZOS)
        self.left_photo = ImageTk.PhotoImage(left_img)
        Label(self.root, image=self.left_photo).place(x=0, y=45, width=650, height=750)

        right_img = Image.open(resource_path("logos", "face_detect.png")).resize((880, 750), Image.Resampling.LANCZOS)
        self.right_photo = ImageTk.PhotoImage(right_img)
        self.right_label = Label(self.root, image=self.right_photo)
        self.right_label.place(x=650, y=45, width=880, height=750)

        # ===== Detect Button =====
        Button(
            self.right_label,
            text="DETECT FACE",
            command=self.start_face_recognition,
            cursor="hand2",
            font=("times new roman", 30, "bold"),
            bg="blue", fg="white"
        ).place(x=350, y=350, width=400, height=70)

        # ===== Accuracy Label =====
        self.acc_label = Label(
            self.right_label,
            text="Accuracy: -- %",
            font=("times new roman", 18, "bold"),
            bg="white", fg="green"
        )
        self.acc_label.place(x=360, y=440)

        self.root.protocol("WM_DELETE_WINDOW", self.stop_camera)

    # ================= DATABASE =================
    def load_students(self):
        conn = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT student_id, name, roll_no, department FROM student")
            data = {int(row[0]): row[1:] for row in cursor.fetchall()}
        finally:
            if conn and conn.is_connected():
                conn.close()
        return data

    # ================= ATTENDANCE =================
    def mark_attendance(self, sid, roll, name, dept):
        today = datetime.now().strftime("%d/%m/%Y")
        attendance_path = resource_path("Attendance.csv")
        with self.attendance_lock:
            rows = []
            if os.path.exists(attendance_path):
                with open(attendance_path, "r", newline="", encoding="utf-8") as f:
                    rows = list(csv.reader(f))
            if not rows:
                rows.append(["ID", "Roll", "Name", "Department", "Time", "Date", "Status"])
            for entry in rows[1:]:
                if len(entry) >= 6 and entry[0] == str(sid) and entry[5] == today:
                    return
            now = datetime.now()
            rows.append([
                str(sid), str(roll), str(name), str(dept),
                now.strftime("%H:%M:%S"), today, "Present"
            ])
            with open(attendance_path, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows(rows)

    # ================= THREAD START =================
    def start_face_recognition(self):
        if self.running:
            return
        self.running = True
        threading.Thread(
            target=self.face_recognition,
            daemon=True
        ).start()

    # ================= FACE RECOGNITION =================
    def face_recognition(self):
        classifier_path = resource_path("classifier.xml")
        cascade_path = resource_path("haarcascade_frontalface_default.xml")
        if not os.path.exists(classifier_path):
            self.root.after(0, lambda: messagebox.showerror("Error", "Classifier not found. Train model first.", parent=self.root))
            self.running = False
            return
        try:
            students = self.load_students()
        except Exception as exc:
            self.root.after(0, lambda: messagebox.showerror("Database Error", str(exc), parent=self.root))
            self.running = False
            return
        face_cascade = cv2.CascadeClassifier(cascade_path)
        if face_cascade.empty():
            self.root.after(0, lambda: messagebox.showerror("Error", "Face detector model could not be loaded", parent=self.root))
            self.running = False
            return
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(classifier_path)

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            self.root.after(0, lambda: messagebox.showerror("Error", "Webcam could not be opened", parent=self.root))
            self.running = False
            return

        while self.running:
            ret, frame = cap.read()
            if not ret:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 10)

            for (x, y, w, h) in faces:
                sid, distance = recognizer.predict(gray[y:y+h, x:x+w])

                # ===== Accuracy Calculation =====
                accuracy = max(0, min(100, 100 - int(distance)))
                self.root.after(0, lambda value=accuracy: self.acc_label.config(text=f"Accuracy: {value}%"))

                if distance <= self.threshold and sid in students:
                    name, roll, dept = students[sid]

                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.putText(frame, f"{name}", (x, y-40),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
                    cv2.putText(frame, f"Accuracy: {accuracy}%", (x, y-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

                    self.mark_attendance(sid, roll, name, dept)

                else:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                    cv2.putText(frame, "Unknown Face", (x, y-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)

            cv2.imshow("Face Recognition", frame)

            if cv2.waitKey(1) == 13:  # ENTER key
                break

        cap.release()
        cv2.destroyAllWindows()
        self.running = False
        self.root.after(0, lambda: self.acc_label.config(text="Accuracy: -- %"))

    # ================= SAFE EXIT =================
    def stop_camera(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    root = Tk()
    face_recog(root)
    root.mainloop()
