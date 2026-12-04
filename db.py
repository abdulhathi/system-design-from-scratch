import sqlite3

DB_PATH = "shop.db"


def connect():
	return sqlite3.connect(DB_PATH)

def setup():
	con = connect()
	con.execute("CREATE TABLE IF NOT EXISTS cart (user TEXT, item TEXT)")
	con.commit()
	con.close()

def add_item(user: str, item: str):
	con = connect()
	con.execute("INSERT INTO cart (user, item) VALUES (?, ?)", (user, item))
	con.commit()
	con.close()

def items(user: str):
	con = connect()
	rows = con.execute("SELECT item FROM cart WHERE user = ?", (user,)).fetchall()
	con.close()
	return [row[0] for row in rows]