# Lucrare de laborator Nr.3: Task Scheduler (cron) Configuration
# Covrig Andrei, grupa I2301
# 2025

## Scopul lucrării
Configurarea unui task scheduler (cron) pentru a automatiza rularea scripturilor.

## Sarcina
Extinderea laboratorului 2 prin configurarea unui task scheduler folosind cron pentru a rula scriptul `currency_exchange_rate.py` conform unui program specific.

## Etapele realizării lucrării
### Pregătire

Am început prin a crea o ramură nouă numită `lab03` în directorul proiectului `automation` folosind comanda `git checkout -b lab03`. 

Apoi, am creat un director nou `lab03` în rădăcina proiectului cu comanda `mkdir lab03` și am copiat toate fișierele din directorul `lab02` în `lab03` folosind comanda `copy lab02\* lab03\`. Am verificat dacă fișierele, inclusiv `currency_exchange_rate.py`, au fost copiate corect cu comanda `dir lab03`.

Am continuat prin a crea fișierul `cronjob` în directorul `lab03`. În acest fișier, am definit două sarcini cron: una pentru a rula zilnic la 6:00 AM scriptul `currency_exchange_rate.py` pentru a obține rata de schimb MDL → EUR pentru ziua precedentă și alta pentru a rula săptămânal, vineri la 17:00, pentru a obține rata MDL → USD pentru săptămâna precedentă. Am folosit comenzi shell pentru a calcula datele dinamice (`$(date -d "yesterday" +%Y-%m-%d)` și `$(date -d "last week" +%Y-%m-%d)`) și am redirecționat ieșirea către `/var/log/cron.log`.

```
0 6 * * * /usr/local/bin/python3 /app/currency_exchange_rate.py --from_currency MDL --to_currency EUR --date $(date -d 'yesterday' +\%Y-\%m-\%d) >> /var/log/cron.log 2>&1
0 17 * * 5 /usr/local/bin/python3 /app/currency_exchange_rate.py --from_currency MDL --to_currency USD --date $(date -d '1 week ago' +\%Y-\%m-\%d) >> /var/log/cron.log 2>&1
```

Apoi, am creat fișierul `entrypoint.sh` în `lab03`, care configurează și pornește cron în container. Am copiat scriptul furnizat, care creează fișierul de log `/var/log/cron.log`, setează permisiuni, exportă variabilele de mediu în `/etc/environment`, monitorizează logurile cu `tail -f` și rulează demonul cron în mod foreground.

```sh
#!/bin/sh

create_log_file() {
    echo "Creating log file..."
    touch /var/log/cron.log
    chmod 666 /var/log/cron.log
    echo "Log file created at /var/log/cron.log"
}

monitor_logs() {
    echo "=== Monitoring cron logs ==="
    tail -f /var/log/cron.log
}

run_cron() {
    echo "=== Starting cron daemon ==="
    exec cron -f
}

env > /etc/environment
create_log_file
monitor_logs &
run_cron
```

Am creat apoi un fișier `Dockerfile` în `lab03` bazat pe imaginea `python:3.12-slim`. Am specificat instalarea `cron` și a bibliotecii requests cu `pip`, am setat directorul de lucru `/app`, am copiat fișierele `currency_exchange_rate.py`, `cronjob` și `entrypoint.sh` în container, am setat permisiuni pentru `cronjob` și `entrypoint.sh`, și am definit `entrypoint.sh` ca punct de intrare.

```dockerfile
FROM python:3.12-slim

# Instalează dependențe: cron și alte pachete necesare
RUN apt-get update && apt-get install -y cron && rm -rf /var/lib/apt/lists/*

# Creează directorul de lucru
WORKDIR /app

# Copiază fișierele în container
COPY currency_exchange_rate.py /app/
COPY cronjob /etc/cron.d/cronjob
COPY entrypoint.sh /app/entrypoint.sh

# Instalează librăriile Python necesare
RUN pip install requests

# Setează permisiuni
RUN chmod 0644 /etc/cron.d/cronjob && \
    chmod +x /app/entrypoint.sh && \
    touch /var/log/cron.log && \
    chmod 666 /var/log/cron.log

# Instalează cronjob-ul
RUN crontab /etc/cron.d/cronjob

# Rulează entrypoint-ul la start
ENTRYPOINT ["/app/entrypoint.sh"]
```

După aceea, am creat fișierul `docker-compose.yml` în `lab03` pentru a construi și rula containerul. Am definit un serviciu `cron-service` care construiește imaginea din `Dockerfile`, setează numele containerului ca `cron-container`, montează un volum `./data:/app/data` pentru salvarea fișierelor JSON. Pentru a permite comunicarea între `cron-container` și containerul API-ului din folderul `lab02prep`, am adăugat proprietatea `networks` pentru a conectat containerul `cron-service` la rețeaua Docker numită `automation-network`. Fără această rețea, scriptul `currency_exchange_rate.py` nu putea accesa API-ul la `http://localhost:8080`.

```yml
services:
  cron-service:
    build: .
    container_name: cron-container
    volumes:
      - ./data:/app/data
    restart: unless-stopped
    networks:
      - automation-network
networks:
  automation-network:
    external: true
```

### Rularea task scheduler-ului

Inițial m-am asigurat  că serverul API din directorul `lab02prep` este activ pe adresa http://localhost:8080.

Apoi din directorul `lab03` am construit și rulat containerul `cron-service`, folosind comenzile `docker-compose build` și `docker-compose up -d`.

![docker-compose](./images/image01.png)

Am testat manual scriptul, accesând containerul cu docker `exec -it cron-container /bin/bash` și rulând `/usr/local/bin/python3 /app/currency_exchange_rate.py --from_currency MDL --to_currency EUR --date 2025-01-01 >> /var/log/cron.log 2>&1`. Am inspectat log-urile cu `cat /var/log/cron.log`, observând mesajele de succes care indicau validarea monedelor, obținerea ratei de schimb și salvarea fișierului JSON în `/app/data`. Apoi, am verificat task-urile programate cu `crontab -l`, care a afișat conținutul fișierului `cronjob`. Pentru a confirma rezultatele, am verificat pe host directorul `./data` cu `dir data`.

![logs](./images/image02.png)

## Concluzii
În cadrul acestei lucrări a fost realizată o soluție de automatizare folosind cron în interiorul unui container Docker, având ca scop rularea periodică a scriptului `currency_exchange_rate.py`. Sistemul a fost configurat pentru a executa automat interogări către un API extern, obținând ratele de schimb valutar conform unui program prestabilit, zilnic și săptămânal.

Pentru a susține această funcționalitate, a fost construită o imagine Docker , care a inclus toate dependențele necesare, precum și fișierele de configurare relevante. Comunicarea cu API-ul a fost realizată prin intermediul unei rețele Docker dedicate, asigurând izolarea și interoperabilitatea între containere.

Rezultatele obținute de script au fost salvate automat în fișiere JSON, într-un volum Docker montat local. Funcționarea corectă a sistemului a fost validată prin analiza log-urilor cron, testarea manuală a scriptului și verificarea fișierelor generate.