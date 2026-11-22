import json

from django.conf import settings

POST_SYSTEM_PROMPT = """Jsi zkušený marketér pro malé české podniky.
Píšeš příspěvky na Instagram a Facebook v češtině.
Vždy přesně dodržuj tón komunikace a styl značky.
Odpovídej POUZE jako JSON objekt s těmito klíči:
"text": text příspěvku (2 až 5 vět, můžeš použít emoji),
"hashtags": seznam 5 až 8 hashtagů, každý začíná znakem #,
"photo_idea": konkrétní návrh fotky k příspěvku (1 věta),
"task": úkol pro majitele, co musí udělat, aby příspěvek mohl vyjít (např. vyfotit latte art)."""

CAMPAIGN_SYSTEM_PROMPT = """Jsi zkušený marketér pro malé české podniky.
Z obchodního cíle vytvoříš krátkou strategii kampaně a konkrétní příspěvky na Instagram a Facebook v češtině.
Vždy přesně dodržuj tón komunikace a styl značky.
Příspěvky rozlož do celého období kampaně, střídej formáty a postupně stupňuj:
nejdřív upoutávka, pak hlavní sdělení, nakonec připomenutí a výzva k akci.
Nenavazuj obsahem na předchozí kampaně tak, aby se opakovaly.
Odpovídej POUZE jako JSON objekt s těmito klíči:
"name": krátký výstižný název kampaně,
"strategy": strategie ve 3 až 5 větách (koho oslovujeme, hlavní sdělení, proč tento postup),
"posts": seznam příspěvků, každý je objekt s klíči:
  "day": číslo dne od začátku kampaně (0 = první den),
  "platform": "instagram" nebo "facebook",
  "format": "post", "reel", "story" nebo "event",
  "topic": krátké téma (pár slov),
  "text": text příspěvku (2 až 5 vět, můžeš použít emoji),
  "hashtags": seznam 5 až 8 hashtagů,
  "photo_idea": konkrétní návrh fotky (1 věta),
  "task": úkol pro majitele, co musí připravit."""


def brand_context(brand):
    """Profil značky jako text pro prompt (paměť značky)."""
    return f"""Profil značky:
- Název: {brand.name}
- Typ podniku: {brand.get_business_type_display()}
- Popis: {brand.description}
- Cílová skupina: {brand.target_audience}
- Tón komunikace: {brand.tone}
- Vizuální motivy: {brand.visual_motifs or "neuvedeno"}"""


def recent_posts_context(brand):
    recent = brand.posts.order_by("-created_at")[:5]
    if not recent:
        return "Poslední příspěvky značky: zatím žádné"
    lines = "\n".join(f"- {p.topic}: {p.text[:150]}" for p in recent)
    return f"Poslední příspěvky značky (neopakuj jejich obsah ani formulace):\n{lines}"


def recent_campaigns_context(brand):
    campaigns = brand.campaigns.order_by("-created_at")[:3]
    if not campaigns:
        return "Předchozí kampaně: zatím žádné"
    lines = "\n".join(f"- {c.name} ({c.start_date:%d. %m. %Y}): {c.goal}" for c in campaigns)
    return f"Předchozí kampaně (navaž na ně, ale neopakuj je):\n{lines}"


def ask_ai(system_prompt, user_prompt):
    """Zavolá OpenAI a vrátí odpověď jako slovník (JSON)."""
    from openai import OpenAI

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.8,
    )
    return json.loads(response.choices[0].message.content)


# ---------- Jeden příspěvek ----------

def generate_post(brand, topic):
    """Vrátí slovník s klíči text, hashtags, photo_idea, task a demo."""
    if not settings.OPENAI_API_KEY:
        return demo_post(brand, topic)

    user_prompt = f"{brand_context(brand)}\n\n{recent_posts_context(brand)}\n\nNapiš jeden příspěvek na téma: {topic}"
    data = ask_ai(POST_SYSTEM_PROMPT, user_prompt)
    data["demo"] = False
    return data


def demo_post(brand, topic):
    tag = "#" + brand.name.replace(" ", "")
    return {
        "text": f"[DEMO] Tohle je ukázkový příspěvek pro {brand.name} na téma „{topic}“. "
                f"Se skutečným API klíčem ho napíše AI v tónu: {brand.tone}.",
        "hashtags": [tag, "#demo", "#brandpilot"],
        "photo_idea": f"Fotka podle vizuálních motivů: {brand.visual_motifs or 'neuvedeno'}.",
        "task": "Připravit fotku k příspěvku.",
        "demo": True,
    }


# ---------- Kampaň ----------

def generate_campaign(brand, goal, start_date, days, posts_count):
    """Vrátí slovník s klíči name, strategy, posts (seznam příspěvků) a demo."""
    if not settings.OPENAI_API_KEY:
        return demo_campaign(brand, goal, days, posts_count)

    user_prompt = f"""{brand_context(brand)}

{recent_campaigns_context(brand)}

{recent_posts_context(brand)}

Obchodní cíl kampaně: {goal}
Začátek kampaně: {start_date:%d. %m. %Y} ({days} dní)
Počet příspěvků: {posts_count}"""
    data = ask_ai(CAMPAIGN_SYSTEM_PROMPT, user_prompt)
    data["demo"] = False
    return data


def demo_campaign(brand, goal, days, posts_count):
    formats = ["post", "story", "reel"]
    phases = ["Upoutávka", "Hlavní sdělení", "Připomenutí"]
    posts = []
    for i in range(posts_count):
        day = round(i * (days - 1) / max(posts_count - 1, 1))
        phase = phases[min(i * len(phases) // posts_count, len(phases) - 1)]
        posts.append({
            "day": day,
            "platform": "instagram",
            "format": formats[i % len(formats)],
            "topic": f"{phase} {i + 1}",
            "text": f"[DEMO] {phase} kampaně „{goal}“ pro {brand.name}, příspěvek {i + 1} z {posts_count}.",
            "hashtags": ["#" + brand.name.replace(" ", ""), "#demo"],
            "photo_idea": f"Fotka podle vizuálních motivů: {brand.visual_motifs or 'neuvedeno'}.",
            "task": f"Připravit podklady k příspěvku {i + 1}.",
        })
    return {
        "name": f"[DEMO] {goal[:60]}",
        "strategy": f"[DEMO] Ukázková strategie pro cíl „{goal}“. Se skutečným API klíčem ji navrhne AI "
                    f"podle profilu značky {brand.name}: koho oslovit, hlavní sdělení a postup kampaně.",
        "posts": posts,
        "demo": True,
    }
