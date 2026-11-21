import json

from django.conf import settings

SYSTEM_PROMPT = """Jsi zkušený marketér pro malé české podniky.
Píšeš příspěvky na Instagram a Facebook v češtině.
Vždy přesně dodržuj tón komunikace a styl značky.
Odpovídej POUZE jako JSON objekt s těmito klíči:
"text": text příspěvku (2 až 5 vět, můžeš použít emoji),
"hashtags": seznam 5 až 8 hashtagů, každý začíná znakem #,
"photo_idea": konkrétní návrh fotky k příspěvku (1 věta),
"task": úkol pro majitele, co musí udělat, aby příspěvek mohl vyjít (např. vyfotit latte art)."""


def build_prompt(brand, topic):
    """Poskládá zadání pro AI z profilu značky, posledních příspěvků a tématu."""
    recent = brand.posts.all()[:5]
    if recent:
        history = "\n".join(f"- {p.topic}: {p.text[:150]}" for p in recent)
    else:
        history = "zatím žádné"

    return f"""Profil značky:
- Název: {brand.name}
- Typ podniku: {brand.get_business_type_display()}
- Popis: {brand.description}
- Cílová skupina: {brand.target_audience}
- Tón komunikace: {brand.tone}
- Vizuální motivy: {brand.visual_motifs or "neuvedeno"}

Poslední příspěvky značky (neopakuj jejich obsah ani formulace):
{history}

Napiš jeden příspěvek na téma: {topic}"""


def generate_post(brand, topic):
    """Vrátí slovník s klíči text, hashtags, photo_idea, task a demo."""
    if not settings.OPENAI_API_KEY:
        return demo_post(brand, topic)

    from openai import OpenAI

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(brand, topic)},
        ],
        response_format={"type": "json_object"},
        temperature=0.8,
    )
    data = json.loads(response.choices[0].message.content)
    data["demo"] = False
    return data


def demo_post(brand, topic):
    """Ukázkový výstup bez volání AI (když chybí API klíč)."""
    tag = "#" + brand.name.replace(" ", "")
    return {
        "text": f"[DEMO] Tohle je ukázkový příspěvek pro {brand.name} na téma „{topic}“. "
                f"Se skutečným API klíčem ho napíše AI v tónu: {brand.tone}.",
        "hashtags": [tag, "#demo", "#brandpilot"],
        "photo_idea": f"Fotka podle vizuálních motivů: {brand.visual_motifs or 'neuvedeno'}.",
        "task": "Připravit fotku k příspěvku.",
        "demo": True,
    }