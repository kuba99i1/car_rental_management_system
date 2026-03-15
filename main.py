from rental_service import RentalService
import sqlite3
from PyQt6.QtWidgets import QMainWindow, QApplication,QPushButton, QDialog, QComboBox, QVBoxLayout, QLabel, QMessageBox, QTableWidget, QTableWidgetItem, QLineEdit
import sys
from PyQt6.QtGui import QAction
from brands_models import brands_models

class RentDialog(QDialog):
    def __init__(self, connection, rental_service):
        super().__init__()

        self.connection = connection
        self.rental_service = rental_service

        self.setWindowTitle("Wypożycz samochód")

        layout = QVBoxLayout()
        label = QLabel("Wybierz samochód")
        layout.addWidget(label)

        self.car_combo = QComboBox()
        layout.addWidget(self.car_combo)

        label_client = QLabel("Wybierz klienta")
        layout.addWidget(label_client)

        self.client_combo = QComboBox()
        layout.addWidget(self.client_combo)

        self.rent_button = QPushButton("Wypożycz")
        layout.addWidget(self.rent_button)

        self.rent_button.clicked.connect(self.rent_car)

        self.setLayout(layout)

        self.load_cars()
        self.load_clients()

    def load_cars(self):

        self.car_combo.clear()

        cursor = self.connection.cursor()
        cursor.execute("SELECT id_samochodu, marka, model FROM Samochody WHERE dostepny = 1")    

        cars = cursor.fetchall()

        for car in cars:
            car_id, marka, model = car
            text = f"{marka} {model}"
            self.car_combo.addItem(text, car_id)

    def load_clients(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT id_klienta, imie, nazwisko FROM Klienci")    

        clients = cursor.fetchall()

        for client in clients:
            client_id, imie, nazwisko = client
            text = f"{imie} {nazwisko}"
            self.client_combo.addItem(text, client_id)

    def rent_car(self):
        car_id = self.car_combo.currentData()
        client_id = self.client_combo.currentData()


        if car_id is None or client_id is None:
            QMessageBox.warning(self, "Błąd", "Wybierz samochód i klienta")
            return
        try:
            self.rental_service.rent_car(car_id, client_id, "2025-01-01")
            QMessageBox.information(
                self,
                "Sukces",
                "Samochód został wypożyczony"
            )

            self.accept()

        except Exception as e:
            QMessageBox.warning(
                self,
                "Błąd",
                str(e)
            )


class AddDialog(QDialog):

    def __init__(self, connection, rental_service):
        super().__init__()

        self.connection = connection 
        self.rental_service = rental_service

        self.setWindowTitle("Dodaj samochód do bazy")

        layout = QVBoxLayout()

        label = QLabel("Podaj dane samochodu który chcesz dodać")
        layout.addWidget(label)

        self.marka_combo = QComboBox()
        self.marka_combo.setPlaceholderText("Wybierz markę...")
        self.marka_combo.addItems(brands_models.keys())  # Dodaj dostępne marki
        self.marka_combo.currentTextChanged.connect(self.update_models)
        layout.addWidget(self.marka_combo)

        
        self.model_combo = QComboBox()
        self.model_combo.setPlaceholderText("Wybierz model...")
        self.update_models()
        layout.addWidget(self.model_combo)

       
        self.rocznik_combo = QComboBox()
        self.rocznik_combo.setPlaceholderText("Wybierz rok produkcji...")
        for year in range(2000, 2026):
            self.rocznik_combo.addItem(str(year))
        layout.addWidget(self.rocznik_combo)

        
        self.dostepny_combo = QComboBox()
        self.dostepny_combo.addItems(["Dostępny", "NIedostępny"])
        
        layout.addWidget(self.dostepny_combo)

        
        self.cena_le = QLineEdit()
        self.cena_le.setPlaceholderText("Podaj cenę...")
        layout.addWidget(self.cena_le)
        
        self.przycisk_dodaj = QPushButton("Dodaj samochód")
        layout.addWidget(self.przycisk_dodaj)

        self.przycisk_dodaj.clicked.connect(self.add_car)

        self.setLayout(layout)

    def add_car(self):
        marka = self.marka_combo.currentText()  
        model = self.model_combo.currentText()  
        rocznik = self.rocznik_combo.currentText()  
        cena_za_dobe = self.cena_le.text()  
        dostepny_tekst = self.dostepny_combo.currentText()
        dostepny = 1 if dostepny_tekst == "Dostępny" else 0 

        if marka != "Select a brand..." and model != "Select a model..." and rocznik != "Select a year" \
                and cena_za_dobe != "" and dostepny != "Select availability...":
            # Wstawienie danych do bazy
            
            self.cursor = self.connection.cursor()

            # Zapisz dane do tabeli Samochody
            self.cursor.execute("INSERT INTO Samochody (marka, model, rocznik, cena_za_dobe, dostepny) VALUES (?, ?, ?, ?, ?)",
                           (marka, model, rocznik, cena_za_dobe, dostepny))

            self.connection.commit()
            
            
            self.accept()  # Zamknij okno dialogowe po dodaniu samochodu
            
    def update_models(self):
        """Aktualizuje listę modeli w zależności od wybranej marki."""
        wybrana_marka = self.marka_combo.currentText()  # Pobierz wybraną markę
        self.model_combo.clear()  # Wyczyść obecne modele
        if wybrana_marka in brands_models:
            self.model_combo.addItems(brands_models[wybrana_marka])  # Dodaj modele dla wybranej marki
        else:
            self.model_combo.addItem("Żaden model nie jest dostępny")

class ReturnDialog(QDialog):
    def __init__(self, connection, rental_service):
        super().__init__()

        self.connection = connection
        self.rental_service = rental_service

        self.setWindowTitle("Zwróć Samochód")

        layout = QVBoxLayout()

        label = QLabel("Wybierz samochód do zwrotu")
        layout.addWidget(label)

        self.car_combo = QComboBox()
        layout.addWidget(self.car_combo)

        self.return_button = QPushButton("Zwróc")
        layout.addWidget(self.return_button)

        self.return_button.clicked.connect(self.return_car)

        self.setLayout(layout)

        self.load_rented_cars()


    def return_car(self):
        car_id = self.car_combo.currentData()

        if car_id is None:
            QMessageBox.warning(self, "Błąd", "Wybierz samochód")
            return

        try:
            self.rental_service.return_car(car_id, "2025-01-10")

            QMessageBox.information(
                self,
                "Sukces",
                "Samochód został zwrócony"
            )

            self.accept()

        except Exception as e:
            QMessageBox.warning(
                self,
                "Błąd",
                str(e)
            )
        

    def load_rented_cars(self):
        self.car_combo.clear()

        cursor = self.connection.cursor()
        cursor.execute("SELECT id_samochodu, marka, model FROM Samochody WHERE dostepny = 0")

        cars = cursor.fetchall()

        for car in cars:
            car_id, marka, model = car
            text = f"{marka} {model}"
            self.car_combo.addItem(text, car_id)

class DeleteDialog(QDialog):

    def __init__(self, connection):
        super().__init__()

        self.connection = connection
        self.setWindowTitle("Usuń samochód")

        layout = QVBoxLayout()

        label = QLabel("Wybierz samochód do usunięcia")
        layout.addWidget(label)

        self.car_combo = QComboBox()
        layout.addWidget(self.car_combo)

        delete_button = QPushButton("Usuń")
        layout.addWidget(delete_button)

        delete_button.clicked.connect(self.delete_car)

        self.setLayout(layout)

        self.load_cars()

    def load_cars(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT id_samochodu, marka, model FROM Samochody")

        for car_id, marka, model in cursor.fetchall():
            self.car_combo.addItem(f"{marka} {model}", car_id)

    def delete_car(self):
        car_id = self.car_combo.currentData()

        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM Samochody WHERE id_samochodu = ?", (car_id,))

        self.connection.commit()

        QMessageBox.information(self, "Sukces", "Samochód usunięty")

        self.accept()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Car Rental Management System")
        self.setFixedWidth(650)
        self.setFixedHeight(400) 
        
        menu = self.menuBar().addMenu("&Plik")
        pomoc = self.menuBar().addMenu("&Pomoc")
        pomoc_akcja = QAction("Informacje", self)
        pomoc.addAction(pomoc_akcja)
        


        self.connection = sqlite3.connect("wypozyczalnia.sqlite")
        self.rental_service = RentalService(self.connection)
        
        wypozycz_akcja = QAction("Wypożycz samochód", self)
        menu.addAction(wypozycz_akcja)
        wypozycz_akcja.triggered.connect(self.open_rent_dialog)

        zwrot_akcja = QAction("Zwróć samochód", self)
        menu.addAction(zwrot_akcja)
        zwrot_akcja.triggered.connect(self.open_return_dialog)

        dodaj_akcja = QAction("Dodaj samochód", self)
        menu.addAction(dodaj_akcja)
        dodaj_akcja.triggered.connect(self.open_add_dialog)

        usun_akcja = QAction("Usun samochód z bazy", self)
        menu.addAction(usun_akcja)
        usun_akcja.triggered.connect(self.open_delete_dialog)

        self.table = QTableWidget()
        self.setCentralWidget(self.table)

        self.load_cars()

    def open_delete_dialog(self):
        dialog = DeleteDialog(self.connection)
        if dialog.exec():
            self.load_cars()
    def open_rent_dialog(self):
        dialog = RentDialog(self.connection, self.rental_service)
        if dialog.exec():
            self.load_cars()
        

    def open_return_dialog(self):
        dialog = ReturnDialog(self.connection, self.rental_service)
        if dialog.exec():
            self.load_cars()

    def open_add_dialog(self):
        dialog = AddDialog(self.connection, self.rental_service)
        if dialog.exec():
            self.load_cars()
    def load_cars(self):
        cursor = self.connection.cursor()
        cursor.execute("""
        SELECT id_samochodu, marka, model, rocznik, cena_za_dobe, dostepny
        FROM Samochody
    """)
        
        cars = cursor.fetchall()

        self.table.setRowCount(len(cars))
        self.table.setColumnCount(6)

        self.table.setHorizontalHeaderLabels(["ID", "Marka", "Model", "Rocznik", "Cena", "Dostępny"])

        for row, car in enumerate(cars):
            for col, value in enumerate(car):
                self.table.setItem(row,col,QTableWidgetItem(str(value)))

        

app = QApplication(sys.argv)
okno = MainWindow()
okno.show()
sys.exit(app.exec())

