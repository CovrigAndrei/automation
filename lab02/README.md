# Lucrare de laborator Nr.2: Crearea unui script Python care interacționează cu un API
# Covrig Andrei, grupa I2301
# 2025

## Scopul lucrării
Crearea un script Python care comunică cu un API web.

## Sarcina
Crearea unui script care interacționează cu un API de conversie valutară pentru a obține rata de schimb între două monede pentru o dată specifică, care salvează rezultatele în fișiere JSON și înregistrează erorile într-un fișier de log.

## Etapele realizării lucrării
### Pregătire

Am descarcat fișierul `lab02prep.zip` atașat temei și l-am dezarhivat. Am deschis fișierul `README.md` din directorul proiectului și am urmat pașii pentru a porni serviciul API.

Am creat un repozitoriu `automation` și l-am clonat local pe computer.

Am creat un director numit `lab02 `în rădăcina proiectului. În noul director am creat fișierul `currency_exchange_rate.py` cu următorul conținut:

```py
import requests
import json
import argparse
import os
import logging
from datetime import datetime

# Configurăm logging-ul
logging.basicConfig(
    filename='error.log',
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Definim calea pentru directorul data
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')

# Validăm formatul datei (YYYY-MM-DD) și verificăm dacă data este între 2025-01-01 și 2025-09-15.
def validate_date(date_str):
    try:
        date = datetime.strptime(date_str, '%Y-%m-%d')
        start_date = datetime(2025, 1, 1)
        end_date = datetime(2025, 9, 15)
        if not (start_date <= date <= end_date):
            raise ValueError("Data trebuie să fie între 2025-01-01 și 2025-09-15")
        return date_str
    except ValueError as e:
        logging.error(f"Invalid date format or out of range: {date_str} - {str(e)}")
        raise ValueError(f"Data invalidă: {date_str}. Folosiți formatul YYYY-MM-DD și verificați intervalul 2025-01-01 - 2025-09-15")

# Verificăm dacă moneda este suportată de API
def validate_currency(currency):
    try:
        response = requests.post(
            'http://localhost:8080/?currencies',
            data={'key': 'EXAMPLE_API_KEY'}
        )
        response.raise_for_status()
        currencies = response.json().get('data', [])
        if currency.upper() not in currencies:
            error_msg = f"Moneda {currency} nu este suportată. Monede disponibile: {currencies}"
            logging.error(error_msg)
            raise ValueError(error_msg)
        return currency.upper()
    except requests.RequestException as e:
        error_msg = f"Eroare la verificarea monedelor: {str(e)}"
        logging.error(error_msg)
        raise ValueError(error_msg)

# Obținem rata de schimb de la API
def get_exchange_rate(from_currency, to_currency, date):
    url = f'http://localhost:8080/?from={from_currency}&to={to_currency}&date={date}'
    try:
        response = requests.post(url, data={'key': 'EXAMPLE_API_KEY'})
        response.raise_for_status()
        data = response.json()
        if data.get('error'):
            error_msg = f"Eroare API: {data['error']}"
            logging.error(error_msg)
            raise ValueError(error_msg)
        return data['data']
    except requests.RequestException as e:
        error_msg = f"Eroare la cererea ratei de schimb ({from_currency} -> {to_currency}, {date}): {str(e)}"
        logging.error(error_msg)
        raise ValueError(error_msg)

# Salvăm datele într-un fișier JSON în directorul data
def save_to_json(data, from_currency, to_currency, date):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        filename = os.path.join(DATA_DIR, f'exchange_{from_currency}_to_{to_currency}_{date}.json')
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)
        print(f"Date salvate în {filename}")
    except IOError as e:
        error_msg = f"Eroare la salvarea fișierului JSON {filename}: {str(e)}"
        logging.error(error_msg)
        raise IOError(error_msg)

# Funcția principală pentru procesarea parametrilor și apelarea API-ului
def main():
    parser = argparse.ArgumentParser(description='Obține rata de schimb între două monede pentru o dată specifică.')
    parser.add_argument('--from_currency', required=True, help='Moneda sursă (ex. USD)')
    parser.add_argument('--to_currency', required=True, help='Moneda destinație (ex. EUR)')
    parser.add_argument('--date', required=True, help='Data în format YYYY-MM-DD')

    try:
        args = parser.parse_args()
        print(f"Parametri: {args.from_currency}, {args.to_currency}, {args.date}")

        from_currency = validate_currency(args.from_currency)
        print(f"Moneda sursă validată: {from_currency}")
        to_currency = validate_currency(args.to_currency)
        print(f"Moneda destinație validată: {to_currency}")
        date = validate_date(args.date)
        print(f"Data validată: {date}")

        data = get_exchange_rate(from_currency, to_currency, date)
        print(f"Rata de schimb: {data}")

        save_to_json(data, from_currency, to_currency, date)

    except ValueError as e:
        logging.error(f"Eroare procesare: {str(e)}")
        print(f"Eroare: {str(e)}")
    except IOError as e:
        logging.error(f"Eroare I/O: {str(e)}")
        print(f"Eroare: {str(e)}")
    except Exception as e:
        logging.error(f"Eroare neașteptată: {str(e)}")
        print(f"Eroare neașteptată: {str(e)}")

if __name__ == '__main__':
    main()
```

Scriptul Python îndeplinește următoarele funcții:

1. Obținerea ratei de schimb între două monede la o dată specificată.

2. Salvarea datelor primite într-un fișier în format JSON.

3. Gestionarea erorilor apărute în timpul cererii către API.

### Rularea scriptului

Pentru a rula scriptul, am instalat Python, precum și biblioteca requests, care permite trimiteri de cereri HTTP către API. M-am asigurat că serverul API este activ pe adresa http://localhost:8080.

Scriptul se rulează din directorul `lab02` folosind comanda `python` și acceptă următorii parametri din linia de comandă:
- `--from_currency`: Moneda sursă (ex. `USD`, `EUR`).
- `--to_currency`: Moneda destinație (ex. `RON`, `UAH`).
- `--date`: Data în format `YYYY-MM-DD`, între 2025-01-01 și 2025-09-15.

#### Exemple de comenzi

1. Obținerea ratei de schimb USD → EUR pentru 1 ianuarie 2025:

```bash
python currency_exchange_rate.py --from_currency USD --to_currency EUR --date 2025-01-01
```
![update](./images/image01.png)

2. Obținerea ratei de schimb EUR → RON pentru 10 martie 2025:

```bash
python currency_exchange_rate.py --from_currency EUR --to_currency RON --date 2025-03-10
```
![update](./images/image02.png)

3. Obținerea ratei de schimb USD → UAH pentru 15 august 2025:

```bash
python currency_exchange_rate.py --from_currency USD --to_currency UAH --date 2025-08-15
```
![update](./images/image03.png)

4. Test cu dată invalidă

```bash
python currency_exchange_rate.py --from_currency USD --to_currency EUR --date 2023-10-01
```
![update](./images/image04.png)

5. Test cu monedă invalidă

```bash
python currency_exchange_rate.py --from_currency XYZ --to_currency EUR --date 2025-01-01
```
![update](./images/image05.png)

## Concluzii
În cadrul acestei lucrări a fost dezvoltat un script Python, care interacționează eficient cu un API web găzduit în Docker pentru a obține rate de schimb valutar. Scriptul trimite cereri POST către API pentru a prelua ratele între două monede pentru o dată specifică, validează parametrii de intrare și gestionează răspunsurile. Datele obținute sunt salvate în fișiere JSON, iar în cazul apariției unor erori, acestea sunt depistate și înregistrate.
