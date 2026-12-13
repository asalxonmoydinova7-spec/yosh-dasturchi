"""Admin paneli uçun login va parol XEŞINI yaratiş.

    python tools/admin_password.py

Parol ekranda kōrinmaydi va heç qayerga saqlanmaydi. Çiqqan ikki qatorni:
- lokal kompyuterda — loyiha ildizidagi .env fayliga,
- serverda — Render → Service → Environment bōlimiga (ADMIN_USERNAME, ADMIN_PASSWORD_HASH) qōying.
Parolni almaştirsangiz, eski admin sessiyalari avtomatik bekor bōladi.
"""

import getpass
import re
import sys

from werkzeug.security import generate_password_hash

MIN_LENGTH = 12


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    username = input("Admin login (masalan: admin_asal): ").strip()
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,40}", username):
        sys.exit("Login 3–40 belgi bōlsin: lotin harflari, raqam, _ . -")
    password = getpass.getpass(f"Parol (kamida {MIN_LENGTH} belgi, ekranda kōrinmaydi): ")
    if len(password) < MIN_LENGTH:
        sys.exit(f"Parol juda qisqa: kamida {MIN_LENGTH} belgi bōlsin.")
    if getpass.getpass("Parolni takrorlang: ") != password:
        sys.exit("Parollar mos kelmadi.")
    print("\nQuyidagi ikki qatorni .env fayliga yoki Render → Environment bōlimiga qōşing:\n")
    print(f"ADMIN_USERNAME={username}")
    print(f"ADMIN_PASSWORD_HASH={generate_password_hash(password)}")


if __name__ == "__main__":
    main()
