import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def resource_path(*parts):
    return os.path.join(BASE_DIR, *parts)


DB_CONFIG = {
    "host": os.getenv("FACE_DB_HOST", "localhost"),
    "port": int(os.getenv("FACE_DB_PORT", "3306")),
    "user": os.getenv("FACE_DB_USER", "root"),
    "password": os.getenv("FACE_DB_PASSWORD", ""),
    "database": os.getenv("FACE_DB_NAME", "face_recog"),
}


def get_db_connection():
    import mysql.connector

    server_config = {key: value for key, value in DB_CONFIG.items() if key != "database"}
    conn = mysql.connector.connect(**server_config)
    cursor = conn.cursor()
    cursor.execute(
        f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` "
        "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    cursor.close()
    conn.close()

    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS student (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id VARCHAR(50) NOT NULL UNIQUE,
            department VARCHAR(100),
            course VARCHAR(100),
            year VARCHAR(20),
            semester VARCHAR(20),
            name VARCHAR(100),
            division VARCHAR(50),
            roll_no VARCHAR(50),
            gender VARCHAR(20),
            dob VARCHAR(20),
            email VARCHAR(150),
            phone VARCHAR(20),
            address VARCHAR(255),
            teacher VARCHAR(100),
            photo_sample VARCHAR(10)
        )
        """
    )
    conn.commit()
    cursor.close()
    return conn
