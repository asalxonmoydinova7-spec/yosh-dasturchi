"""Gunicorn sozlamalari — bulutli serverda (Render, Railway) işga tuşiriş uçun.

Işga tuşiriş:  gunicorn -c gunicorn.conf.py app:app
"""

import os

# Platforma PORT ōzgaruvçisini ōzi beradi (Render: 10000, Railway: tasodifiy)
bind = f"0.0.0.0:{os.environ.get('PORT', '10000')}"

# Bitta jarayon + bir neça oqim: SQLite bazasi va spamdan himoya (xotiradagi hisoblagiç)
# bitta jarayonda tōḡri işlaydi. Kiçik va ōrta sayt uçun yetarli.
workers = int(os.environ.get("WEB_CONCURRENCY", "1"))
worker_class = "gthread"
threads = int(os.environ.get("GUNICORN_THREADS", "8"))

timeout = 60
graceful_timeout = 20
keepalive = 5

accesslog = "-"
errorlog = "-"
loglevel = os.environ.get("LOG_LEVEL", "info")
