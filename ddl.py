import os
import datetime
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def log(text):
    f = open("log.txt", "a", encoding="utf-8")

    f.write(str(datetime.datetime.now())[:19] + " | " + str(text) + "\n")

    f.close()


def get_conn():
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS"),
        database=os.getenv("DB_NAME")
    )

    return conn


def create_tables():
    log("Creating database and tables")

    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS")
    )

    cur = conn.cursor()

    cur.execute("CREATE DATABASE IF NOT EXISTS " + os.getenv("DB_NAME") + " CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")

    conn.commit()

    cur.close()
    conn.close()

    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_number INT AUTO_INCREMENT PRIMARY KEY,
            telegram_id BIGINT NOT NULL UNIQUE,
            first_name VARCHAR(100),
            username VARCHAR(100),
            created_at DATETIME NOT NULL
        ) AUTO_INCREMENT=100001
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INT AUTO_INCREMENT PRIMARY KEY,
            customer_number INT NOT NULL,
            product VARCHAR(50) NOT NULL,
            plan VARCHAR(50) NOT NULL,
            price INT NOT NULL,
            transaction_code CHAR(9) NOT NULL UNIQUE,
            activation_code CHAR(9) NOT NULL UNIQUE,
            start_date DATE NOT NULL,
            end_date DATE NOT NULL,
            created_at DATETIME NOT NULL,
            FOREIGN KEY (customer_number) REFERENCES customers(customer_number)
        )
    """)

    conn.commit()

    cur.close()
    conn.close()

    log("Tables are ready")
