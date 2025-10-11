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