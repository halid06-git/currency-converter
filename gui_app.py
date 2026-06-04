import sys
import requests

from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, 
    QHBoxLayout, QComboBox, QLineEdit, QMessageBox, QFrame )
from PyQt5.QtCore import Qt

SERVER_URL = "http://127.0.0.1:8000/convert"

class CurrencyConverter(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("💱 Конвертер валют")
        self.setGeometry(300, 200, 700, 380)

        self.currencies = [
            "USD — Доллар США",
            "EUR — Евро",
            "RUB — Российский рубль",
            "GBP — Фунт стерлингов (Великобритания)",
            "JPY — Японская иена",
            "CNY — Китайский юань",
            "CAD — Канадский доллар",
            "AUD — Австралийский доллар",
            "CHF — Швейцарский франк",
            "HKD — Гонконгский доллар",
            "SGD — Сингапурский доллар",
            "SEK — Шведская крона",
            "NOK — Норвежская крона",
            "DKK — Датская крона",
            "NZD — Новозеландский доллар",
            "MXN — Мексиканское песо",
            "BRL — Бразильский реал",
            "INR — Индийская рупия",
            "KRW — Южнокорейская вона",
            "TRY — Турецкая лира",
            "ZAR — Южноафриканский рэнд",
            "PLN — Польский злотый",
            "THB — Тайский бат",
            "IDR — Индонезийская рупия",
            "AED — Дирхам ОАЭ",
            "SAR — Саудовский риял",
            "MYR — Малайзийский ринггит",
            "CZK — Чешская крона",
            "HUF — Венгерский форинт",
            "ILS — Израильский шекель",
            "CLP — Чилийское песо",
            "ARS — Аргентинское песо",
            "PKR — Пакистанская рупия",
            "EGP — Египетский фунт",
            "UAH — Украинская гривна",
            "KZT — Казахстанский тенге",
            "VND — Вьетнамский донг",
            "NGN — Нигерийская найра",
            "BDT — Бангладешская така",
            "RON — Румынский лей",
        ]
        
        self.currency_codes = [c.split(" — ")[0] for c in self.currencies]
        self.init_ui()
        self.set_styles()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)

        title = QLabel("Конвертер валют")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)

        card = QFrame()
        card.setObjectName("card")

        card_layout = QVBoxLayout()
        card_layout.setSpacing(15)

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("Введите сумму конвертации")

        self.from_currency = QComboBox()
        self.from_currency.addItems(self.currencies)
        self.from_currency.setMinimumContentsLength(30)

        self.to_currency = QComboBox()
        self.to_currency.addItems(self.currencies)
        self.to_currency.setMinimumContentsLength(30)

        currency_layout = QHBoxLayout()
        currency_layout.addWidget(self.from_currency)
        currency_layout.addWidget(self.to_currency)

        self.convert_button = QPushButton("Конвертировать")
        self.convert_button.clicked.connect(self.convert_currency)

        self.result_label = QLabel("Результат появится здесь")
        self.result_label.setObjectName("result")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setWordWrap(True)

        card_layout.addWidget(self.amount_input)
        card_layout.addWidget(QLabel("Выберите из какой валюты в какую конвертировать"))
        card_layout.addLayout(currency_layout)
        card_layout.addWidget(self.convert_button)
        card_layout.addWidget(self.result_label)
        card.setLayout(card_layout)

        main_layout.addWidget(title)
        main_layout.addWidget(card)
        self.setLayout(main_layout)

    def set_styles(self):
        self.setStyleSheet("""
                        QWidget {
                background-color: #FFF8F0;
                color: #5C3D2E;
                font-family: Segoe UI;
                font-size: 14px;
            }

            #title {
                font-size: 28px;
                font-weight: bold;
                color: #D9892B;
                margin-bottom: 10px;
            }

            #card {
                background-color: #FFF8F0;
                border-radius: 20px;
                padding: 25px;
                border: 2px solid #F0DDB0;
            }

            QLabel {
                font-size: 20px;
                font-weight: 600;
            }

            QLineEdit {
                background-color: #FFF5E6;
                border: 2px solid #E8D5A3;
                border-radius: 12px;
                padding: 12px;
                color: #5C3D2E;
                font-size: 15px;
            }

            QLineEdit:focus {
                border: 2px solid #D9892B;
            }

            QComboBox {
                background-color: #FFF5E6;
                border: 2px solid #E8D5A3;
                border-radius: 12px;
                padding: 10px;
                color: #5C3D2E;
                min-height: 20px;
            }

            QComboBox:hover {
                border: 2px solid #D9892B;
            }

            QComboBox::drop-down {
                border: none;
            }

            QComboBox QAbstractItemView {
                background-color: #FFF5E6;
                color: #5C3D2E;
                selection-background-color: #D9892B;
                border-radius: 10px;
                padding: 4px;
            }

            QComboBox QAbstractItemView::item {
                padding: 8px 12px;
                border-radius: 6px;
                min-height: 28px;
            }

            QComboBox QAbstractItemView::item:selected {
                background-color: #E8A94E;
                color: white;
            }

            QScrollBar:vertical {
                background: #F5E6CC;
                width: 8px;
                border-radius: 4px;
                margin: 4px 2px;
            }

            QScrollBar::handle:vertical {
                background: #D9892B;
                border-radius: 4px;
                min-height: 30px;
            }

            QScrollBar::handle:vertical:hover {
                background: #E8A94E;
            }

            QScrollBar::handle:vertical:pressed {
                background: #B86F1A;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }

            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {
                background: none;
            }

            QPushButton {
                background-color: #D9892B;
                border: none;
                border-radius: 14px;
                padding: 14px;
                color: white;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #E8A94E;
            }

            QPushButton:pressed {
                background-color: #B86F1A;
            }

            #result {
                background-color: #FFF5E6;
                border-radius: 14px;
                padding: 20px;
                font-size: 18px;
                font-weight: bold;
                color: #D9892B;
                border: 1px solid #E8D5A3;
            }
        """)

    def convert_currency(self):
        try:
            amount = float(self.amount_input.text())

            payload = {
                "from_currency": self.currency_codes[self.from_currency.currentIndex()],
                "to_currency": self.currency_codes[self.to_currency.currentIndex()],
                "amount": amount
            }

            response = requests.post(SERVER_URL, json=payload)

            if response.status_code == 200:
                data = response.json()

                result_text = (
                    f"{data['amount']} {data['from_currency']} = {data['converted_amount']} {data['to_currency']}\n\n"
                    f"Курс: {data['rate']}"
                )

                self.result_label.setText(result_text)

            else:
                error = response.json().get("detail", "Неизвестная ошибка")

                QMessageBox.warning(
                    self,
                    "Ошибка",
                    error
                )

        except ValueError:
            QMessageBox.warning(
                self,
                "Ошибка",
                "Введите корректное число"
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Ошибка",
                str(e)
            )

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CurrencyConverter()
    window.show()
    sys.exit(app.exec_())