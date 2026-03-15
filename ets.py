import sqlite3

connection = sqlite3.connect("wypozyczalnia.sqlite")
cursor = connection.cursor()


cursor.execute("""
SELECT s.id_samochodu, s.marka, s.model, w.data_zwrotu
FROM Samochody s
LEFT JOIN Wypozyczenia w
ON s.id_samochodu = w.id_samochodu
""")

print(cursor.fetchall())