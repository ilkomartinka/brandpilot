# BrandPilot

AI markeťák pro malé podniky (kavárny, salony, studia). Uživatel jednou vyplní profil značky
a aplikace podle něj generuje příspěvky na sociální sítě v jednotném stylu značky.

Ročníkový projekt, SPŠE Ječná, 2026/2027.

## Technologie
- Python, Django
- OpenAI API (gpt-4o-mini), demo režim bez API klíče
- Tailwind CSS, HTMX, FullCalendar
- SQLite (vývoj), PostgreSQL (produkce)

## Hotové funkce
- registrace a přihlášení
- profily značek (víc na jeden účet)
- generování příspěvku s „pamětí značky“ (profil + poslední příspěvky v promptu)
- ukládání příspěvků a navržených úkolů

## Spuštění
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Pro skutečnou AI vytvoř soubor `.env` s řádkem `OPENAI_API_KEY=tvuj-klic`. Bez něj aplikace běží v demo režimu.