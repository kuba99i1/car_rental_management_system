class RentalService:
    def __init__(self, connection):
        self.connection = connection


    def rent_car(self,car_id, klient_id, data_wypozyczenia):
        cursor = self.connection.cursor()
        cursor.execute("SELECT dostepny FROM Samochody WHERE id_samochodu =?",(car_id,))
        wynik = cursor.fetchone()
        print("DEBUG wynik:", wynik)
        

        if wynik is None:
            raise ValueError("Samochód nie istnieje")
        if not wynik[0]:
            raise ValueError("Samochód niedostępny")

        cursor.execute("INSERT INTO Wypozyczenia (id_klienta,id_samochodu,data_wypozyczenia,data_zwrotu)" \
        "VALUES (?,?,?,?)", (klient_id, car_id, data_wypozyczenia, None ))

        cursor.execute("UPDATE Samochody SET dostepny = 0 WHERE id_samochodu = ?",(car_id,))
        self.connection.commit()

    def return_car(self, car_id, data_zwrotu):
        cursor = self.connection.cursor()
        cursor.execute("SELECT id_wypozyczenia FROM Wypozyczenia WHERE" \
         " id_samochodu =? AND data_zwrotu IS NULL",(car_id,))
        wynik = cursor.fetchone()

        if wynik is None:
            raise ValueError("Brak aktywnego wypożyczenia")
         
        cursor.execute("UPDATE Wypozyczenia SET data_zwrotu=? WHERE id_wypozyczenia=?",(data_zwrotu,wynik[0]))
            
        cursor.execute("UPDATE Samochody SET dostepny =1 WHERE id_samochodu = ?",(car_id,))
        self.connection.commit()
         