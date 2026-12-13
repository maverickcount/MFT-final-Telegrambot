import datetime
import ddl


def add_customer(telegram_id, first_name, username):
    try:
        conn = ddl.get_conn()
        cur = conn.cursor()

        sql = "INSERT INTO customers (telegram_id, first_name, username, created_at) VALUES (%s, %s, %s, %s)"
        cur.execute(sql, (telegram_id, first_name, username, datetime.datetime.now()))

        conn.commit()

        cur.close()
        conn.close()

        ddl.log("New customer added: " + str(telegram_id))

        return True

    except Exception as e:
        ddl.log("Error adding customer: " + str(e))

        return False


def add_order(customer_number, product, plan, price, transaction_code, activation_code, start_date, end_date):
    try:
        conn = ddl.get_conn()
        cur = conn.cursor()

        sql = "INSERT INTO orders (customer_number, product, plan, price, transaction_code, activation_code, start_date, end_date, created_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
        cur.execute(sql, (customer_number, product, plan, price, transaction_code, activation_code, start_date, end_date, datetime.datetime.now()))

        conn.commit()

        cur.close()
        conn.close()

        ddl.log("Order saved | customer " + str(customer_number) + " | price " + str(price) + " | transaction " + transaction_code + " | code " + activation_code)

        return True

    except Exception as e:
        ddl.log("Error adding order: " + str(e))

        return False
