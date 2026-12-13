import ddl


def get_customer(telegram_id):
    conn = ddl.get_conn()
    cur = conn.cursor()

    cur.execute("SELECT customer_number, first_name FROM customers WHERE telegram_id = %s", (telegram_id,))
    row = cur.fetchone()

    cur.close()
    conn.close()

    return row


def transaction_exists(code):
    conn = ddl.get_conn()
    cur = conn.cursor()

    cur.execute("SELECT id FROM orders WHERE transaction_code = %s", (code,))
    row = cur.fetchone()

    cur.close()
    conn.close()

    if row is None:
        return False
    else:
        return True


def activation_exists(code):
    conn = ddl.get_conn()
    cur = conn.cursor()

    cur.execute("SELECT id FROM orders WHERE activation_code = %s", (code,))
    row = cur.fetchone()

    cur.close()
    conn.close()

    if row is None:
        return False
    else:
        return True


def get_orders(customer_number):
    conn = ddl.get_conn()
    cur = conn.cursor()

    cur.execute("SELECT product, plan, activation_code, start_date, end_date FROM orders WHERE customer_number = %s ORDER BY id DESC", (customer_number,))
    rows = cur.fetchall()

    cur.close()
    conn.close()

    return rows
