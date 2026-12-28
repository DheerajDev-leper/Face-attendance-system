from tkinter import *
from PIL import Image, ImageTk
from tkinter import ttk, messagebox
import mysql.connector
import cv2
import os
import re

from config import get_db_connection, resource_path


class Student:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition Attendance System")

        # ================= VARIABLES =================
        self.var_dep = StringVar(value="Select Department")
        self.var_course = StringVar(value="Select Course")
        self.var_year = StringVar(value="Select Year")
        self.var_semester = StringVar(value="Select Semester")
        self.var_std_id = StringVar()
        self.var_std_name = StringVar()
        self.var_div = StringVar()
        self.var_gender = StringVar(value="Select Gender")
        self.var_dob = StringVar()
        self.var_roll = StringVar()
        self.var_email = StringVar()
        self.var_phone = StringVar()
        self.var_address = StringVar()
        self.var_teacher = StringVar()
        self.var_radio = StringVar(value="No")

        self.setup_ui()
        self.fetch_data()

    # ================= DATABASE =================
    def get_conn(self):
        return get_db_connection()

    # ================= UI =================
    def setup_ui(self):
        header = Image.open(resource_path("logos", "image.png")).resize((510, 130), Image.Resampling.LANCZOS)
        self.header_photo = ImageTk.PhotoImage(header)
        for i in range(3):
            Label(self.root, image=self.header_photo).place(x=510 * i, y=0, width=510, height=130)

        bg = Image.open(resource_path("logos", "10450447.png")).resize((1530, 660), Image.Resampling.LANCZOS)
        self.bg_photo = ImageTk.PhotoImage(bg)
        bg_label = Label(self.root, image=self.bg_photo)
        bg_label.place(x=0, y=130, width=1530, height=660)

        Label(bg_label, text="STUDENT MANAGEMENT SYSTEM",
              font=("times new roman", 35, "bold"),
              bg="white", fg="red").place(x=0, y=0, width=1530, height=50)

        main = Frame(bg_label, bg="white", bd=2)
        main.place(x=10, y=55, width=1510, height=595)

        self.build_left(main)
        self.build_right(main)

    # ================= LEFT PANEL =================
    def build_left(self, parent):
        left = LabelFrame(parent, text="Student Details",
                          font=("times new roman", 12, "bold"),
                          bg="white", bd=2, relief=RIDGE)
        left.place(x=10, y=10, width=740, height=570)

        frame = LabelFrame(left, text="Class Student Information",
                           font=("times new roman", 12, "bold"),
                           bg="white", bd=2, relief=RIDGE)
        frame.place(x=5, y=10, width=725, height=540)

        # ===== Comboboxes =====
        self.combo(frame, "Department", self.var_dep,
                   ("Select Department", "Computer", "IT", "ENTC", "Mechanical"), 0, 0)
        self.combo(frame, "Course", self.var_course,
                   ("Select Course", "FE", "SE", "TE", "BE"), 0, 2)
        self.combo(frame, "Year", self.var_year,
                   ("Select Year", "2021-22", "2022-23", "2023-24"), 1, 0)
        self.combo(frame, "Semester", self.var_semester,
                   ("Select Semester", "Semester 1", "Semester 2"), 1, 2)

        # ===== Entries =====
        self.entry(frame, "Student ID", self.var_std_id, 2, 0)
        self.entry(frame, "Name", self.var_std_name, 2, 2)
        self.entry(frame, "Division", self.var_div, 3, 0)
        self.entry(frame, "Roll No", self.var_roll, 3, 2)
        self.entry(frame, "DOB (DD/MM/YYYY)", self.var_dob, 4, 0)
        self.entry(frame, "Email", self.var_email, 4, 2)
        self.entry(frame, "Phone", self.var_phone, 5, 0)
        self.entry(frame, "Address", self.var_address, 5, 2)
        self.entry(frame, "Teacher", self.var_teacher, 6, 0)

        self.combo(frame, "Gender", self.var_gender,
                   ("Select Gender", "Male", "Female", "Other"), 6, 2)

        # ===== Radio =====
        Radiobutton(frame, text="Take Photo Sample", variable=self.var_radio,
                    value="Yes", bg="white").place(x=5, y=300)
        Radiobutton(frame, text="No Photo Sample", variable=self.var_radio,
                    value="No", bg="white").place(x=180, y=300)

        # ===== Buttons =====
        btn = Frame(frame, bg="white")
        btn.place(x=5, y=330, width=700, height=120)

        Button(btn, text="Save", width=15, command=self.add_data,
               bg="blue", fg="white").grid(row=0, column=0, padx=5)
        Button(btn, text="Update", width=15, command=self.update_data,
               bg="blue", fg="white").grid(row=0, column=1, padx=5)
        Button(btn, text="Delete", width=15, command=self.delete_data,
               bg="blue", fg="white").grid(row=0, column=2, padx=5)
        Button(btn, text="Reset", width=15, command=self.reset_data,
               bg="blue", fg="white").grid(row=0, column=3, padx=5)

        Button(btn, text="TAKE PHOTO SAMPLE",
               width=35, command=self.generate_data,
               bg="green", fg="white").grid(row=1, column=0, columnspan=4, pady=10)

    # ================= RIGHT PANEL =================
    def build_right(self, parent):
        right = LabelFrame(parent, text="Student Database",
                           font=("times new roman", 12, "bold"),
                           bg="white", bd=2, relief=RIDGE)
        right.place(x=760, y=10, width=740, height=570)

        frame = Frame(right, bg="white")
        frame.place(x=5, y=5, width=725, height=550)

        scroll_y = ttk.Scrollbar(frame, orient=VERTICAL)
        scroll_y.pack(side=RIGHT, fill=Y)

        self.student_table = ttk.Treeview(
            frame,
            columns=(
                "id","student_id","department","course","year","semester",
                "name","division","roll","gender","dob",
                "email","phone","address","teacher","photo"
            ),
            show="headings",
            yscrollcommand=scroll_y.set
        )
        scroll_y.config(command=self.student_table.yview)

        for col in self.student_table["columns"]:
            self.student_table.heading(col, text=col.upper())
            self.student_table.column(col, width=100)

        self.student_table.pack(fill=BOTH, expand=1)
        self.student_table.bind("<ButtonRelease>", self.get_cursor)

    # ================= HELPERS =================
    def combo(self, parent, text, var, values, r, c):
        Label(parent, text=text, bg="white").grid(row=r, column=c, sticky=W, padx=5, pady=5)
        ttk.Combobox(parent, textvariable=var, values=values,
                     state="readonly", width=18).grid(row=r, column=c+1, padx=5)

    def entry(self, parent, text, var, r, c):
        Label(parent, text=text, bg="white").grid(row=r, column=c, sticky=W, padx=5, pady=5)
        ttk.Entry(parent, textvariable=var, width=20).grid(row=r, column=c+1, padx=5)

    # ================= VALIDATION =================
    def validate_inputs(self):
        student_id = self.var_std_id.get().strip()
        if not student_id:
            return "Student ID required"
        if not re.fullmatch(r"\d+", student_id):
            return "Student ID must contain digits only"
        if not self.var_std_name.get().strip():
            return "Student Name required"
        if self.var_dep.get() == "Select Department":
            return "Select Department"
        if self.var_course.get() == "Select Course":
            return "Select Course"
        if self.var_year.get() == "Select Year":
            return "Select Year"
        if self.var_semester.get() == "Select Semester":
            return "Select Semester"
        if self.var_gender.get() == "Select Gender":
            return "Select Gender"
        if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", self.var_dob.get()):
            return "DOB must be DD/MM/YYYY"
        if not re.fullmatch(r"\d{10}", self.var_phone.get()):
            return "Phone must be 10 digits"
        email = self.var_email.get().strip()
        if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return "Enter a valid email address"
        return None

    # ================= CRUD =================
    def add_data(self):
        error = self.validate_inputs()
        if error:
            messagebox.showerror("Error", error)
            return
        conn = None
        try:
            conn = self.get_conn()
            cur = conn.cursor()
            cur.execute("""
            INSERT INTO student (
                student_id, department, course, year, semester, name, division,
                roll_no, gender, dob, email, phone, address, teacher, photo_sample
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                self.var_std_id.get().strip(), self.var_dep.get(), self.var_course.get(),
                self.var_year.get(), self.var_semester.get(),
                self.var_std_name.get().strip(), self.var_div.get().strip(), self.var_roll.get().strip(),
                self.var_gender.get(), self.var_dob.get().strip(), self.var_email.get().strip(),
                self.var_phone.get().strip(), self.var_address.get().strip(),
                self.var_teacher.get().strip(), self.var_radio.get()
            ))
            conn.commit()
            messagebox.showinfo("Success", "Student added successfully")
            self.fetch_data()
        except mysql.connector.Error as exc:
            if conn:
                conn.rollback()
            messagebox.showerror("Database Error", str(exc))
        finally:
            if conn and conn.is_connected():
                conn.close()

    def fetch_data(self):
        conn = None
        try:
            conn = self.get_conn()
            cur = conn.cursor()
            cur.execute("SELECT * FROM student ORDER BY id")
            self.student_table.delete(*self.student_table.get_children())
            for row in cur.fetchall():
                self.student_table.insert("", END, values=row)
        except mysql.connector.Error as exc:
            messagebox.showerror("Database Error", str(exc))
        finally:
            if conn and conn.is_connected():
                conn.close()

    def get_cursor(self, _):
        row = self.student_table.item(self.student_table.focus())["values"]
        if row:
            self.var_std_id.set(row[1])
            self.var_dep.set(row[2])
            self.var_course.set(row[3])
            self.var_year.set(row[4])
            self.var_semester.set(row[5])
            self.var_std_name.set(row[6])
            self.var_div.set(row[7])
            self.var_roll.set(row[8])
            self.var_gender.set(row[9])
            self.var_dob.set(row[10])
            self.var_email.set(row[11])
            self.var_phone.set(row[12])
            self.var_address.set(row[13])
            self.var_teacher.set(row[14])
            self.var_radio.set(row[15])

    def update_data(self):
        error = self.validate_inputs()
        if error:
            messagebox.showerror("Error", error)
            return
        conn = None
        try:
            conn = self.get_conn()
            cur = conn.cursor()
            cur.execute("""
            UPDATE student SET
            department=%s, course=%s, year=%s, semester=%s, name=%s,
            division=%s, roll_no=%s, gender=%s, dob=%s, email=%s,
            phone=%s, address=%s, teacher=%s, photo_sample=%s
            WHERE student_id=%s
            """, (
                self.var_dep.get(), self.var_course.get(), self.var_year.get(),
                self.var_semester.get(), self.var_std_name.get().strip(), self.var_div.get().strip(),
                self.var_roll.get().strip(), self.var_gender.get(), self.var_dob.get().strip(),
                self.var_email.get().strip(), self.var_phone.get().strip(), self.var_address.get().strip(),
                self.var_teacher.get().strip(), self.var_radio.get(), self.var_std_id.get().strip()
            ))
            conn.commit()
            if cur.rowcount == 0:
                messagebox.showwarning("Not Found", "No student matched that Student ID")
            else:
                messagebox.showinfo("Success", "Student updated successfully")
            self.fetch_data()
        except mysql.connector.Error as exc:
            if conn:
                conn.rollback()
            messagebox.showerror("Database Error", str(exc))
        finally:
            if conn and conn.is_connected():
                conn.close()

    def delete_data(self):
        student_id = self.var_std_id.get().strip()
        if not student_id:
            messagebox.showerror("Error", "Select or enter a Student ID")
            return
        if not messagebox.askyesno("Delete", f"Delete student {student_id}?"):
            return
        conn = None
        try:
            conn = self.get_conn()
            cur = conn.cursor()
            cur.execute("DELETE FROM student WHERE student_id=%s", (student_id,))
            conn.commit()
            if cur.rowcount:
                messagebox.showinfo("Success", "Student deleted successfully")
            else:
                messagebox.showwarning("Not Found", "No student matched that Student ID")
            self.fetch_data()
        except mysql.connector.Error as exc:
            if conn:
                conn.rollback()
            messagebox.showerror("Database Error", str(exc))
        finally:
            if conn and conn.is_connected():
                conn.close()

    # ================= FACE DATA =================
    def generate_data(self):
        student_id = self.var_std_id.get().strip()
        if not re.fullmatch(r"\d+", student_id):
            messagebox.showerror("Error", "Enter a valid Student ID before capturing photos")
            return

        cascade_path = resource_path("haarcascade_frontalface_default.xml")
        face_classifier = cv2.CascadeClassifier(cascade_path)
        if face_classifier.empty():
            messagebox.showerror("Error", "Face detector model could not be loaded")
            return

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            messagebox.showerror("Error", "Webcam could not be opened")
            return

        img_id = 0
        data_dir = resource_path("data")
        os.makedirs(data_dir, exist_ok=True)

        while True:
            ret, frame = cap.read()
            if not ret:
                messagebox.showerror("Error", "Could not read frames from webcam")
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_classifier.detectMultiScale(gray, 1.3, 5)

            for (x, y, w, h) in faces:
                img_id += 1
                face = cv2.resize(gray[y:y+h, x:x+w], (450, 450))
                cv2.imwrite(os.path.join(data_dir, f"user.{student_id}.{img_id}.jpg"), face)
                cv2.imshow("Capturing Faces", face)

            key = cv2.waitKey(1) & 0xFF
            if key in (13, 27) or img_id == 100:
                break

        cap.release()
        cv2.destroyAllWindows()
        if img_id:
            messagebox.showinfo("Result", f"{img_id} face samples generated successfully")
        else:
            messagebox.showwarning("Warning", "No face samples were captured")

    def reset_data(self):
        self.var_dep.set("Select Department")
        self.var_course.set("Select Course")
        self.var_year.set("Select Year")
        self.var_semester.set("Select Semester")
        self.var_gender.set("Select Gender")
        for var in [
            self.var_std_id, self.var_std_name, self.var_div,
            self.var_roll, self.var_dob, self.var_email,
            self.var_phone, self.var_address, self.var_teacher
        ]:
            var.set("")
        self.var_radio.set("No")


if __name__ == "__main__":
    root = Tk()
    Student(root)
    root.mainloop()
