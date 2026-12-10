# BrandPilot – nový styl (matné sklo + 3D vlny) se světlým a tmavým režimem

## Co je nového
- Celý web ve stylu z návrhu: matné sklo, lesklé 3D vlny a koule v pozadí, svítící tlačítka.
- **Přepínač ☀/☾** (dole v menu, na úvodní stránce a u přihlášení). Volba se pamatuje v prohlížeči. Výchozí je tmavý režim.
- **Úvodní stránka** pro nepřihlášené na adrese `/` (Marketing na autopilota + „Jak to funguje“). Přihlášený na `/` vidí generátor jako dřív.
- Zůstaly všechny efekty z minula (záře za myší, konfety, psací stroj…).
- Drobnost: u úkolů je místo „Brand“ česky „Značka“.

## Nahrání
1. Rozbal ZIP přímo do `C:\Users\ilkom\brandpilot` a potvrď „Nahradit soubory“ (složky sedí na projekt).
2. **Ručně uprav jeden řádek** v `config/settings.py` (celý soubor neposílám, ať nepřepíšu tvoje nastavení):
   `LOGOUT_REDIRECT_URL = "login"`  →  `LOGOUT_REDIRECT_URL = "generate"`
   (po odhlášení se ukáže úvodní stránka) → **Ctrl+S**
3. `python manage.py runserver` → http://127.0.0.1:8000 → v prohlížeči **Ctrl+F5**.
4. Odhlas se a uvidíš úvodní stránku. Přepínačem vyzkoušej oba režimy.

Migrace není potřeba.

## Jak to funguje (na obhajobu)
- `tailwind.config = { darkMode: "class" }` → třídy `dark:...` platí, jen když má `<html>` třídu `dark`.
- Sdílené třídy (.card, .btn-primary, .chip…) v base.html mají světlou podobu a za `dark:` tmavou.
- `toggleTheme()` ve wow.js přidá/odebere třídu `dark` a uloží volbu do `localStorage`.
  Malý skript v `<head>` ji nastaví ještě před vykreslením, takže stránka neproblikne.
- Vlny jsou SVG v `core/partials/background.html`; barvy pro oba režimy jsou ve wow.css.
- `home_view` ve views.py: nepřihlášený → landing.html, přihlášený → generate_view.

Commit: `git add .` → `git commit -m "Novy styl, svetly a tmavy rezim, uvodni stranka"` → `git push`
