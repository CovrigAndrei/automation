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
            raise ValueError("Data trebuie sa fie intre 2025-01-01 si 2025-09-15")
        return date_str
    except ValueError as e:
        logging.error(f"Invalid date format or out of range: {date_str} - {str(e)}")
        raise ValueError(f"Data invalida: {date_str}. Folositi formatul YYYY-MM-DD și verificati intervalul 2025-01-01 - 2025-09-15")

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
            error_msg = f"Moneda {currency} nu este suportata. Monede disponibile: {currencies}"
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
        print(f"Eroare: {str(e)}")
    except IOError as e:
        logging.error(f"Eroare I/O: {str(e)}")
        print(f"Eroare: {str(e)}")
    except Exception as e:
        logging.error(f"Eroare neașteptată: {str(e)}")
        print(f"Eroare neașteptată: {str(e)}")

if __name__ == '__main__':
    main()