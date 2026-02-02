import psycopg2

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="inventory",
        user="rushikesh",
        password="1234r"
    )
