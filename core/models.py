from django.conf import settings
from django.db import models


class BrandProfile(models.Model):
    BUSINESS_TYPES = [
        ("cafe", "Kavárna / bistro"),
        ("salon", "Kosmetický / kadeřnický salon"),
        ("studio", "Studio (fitness, jóga, tanec…)"),
        ("other", "Jiné"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="brand_profiles",
    )
    name = models.CharField("Název podniku", max_length=100)
    business_type = models.CharField("Typ podniku", max_length=20, choices=BUSINESS_TYPES)
    description = models.TextField("Popis podniku")
    target_audience = models.TextField("Cílová skupina")
    tone = models.CharField("Tón komunikace", max_length=200)
    visual_motifs = models.CharField("Vizuální motivy", max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Profil značky"
        verbose_name_plural = "Profily značek"

    def __str__(self):
        return self.name

class Post(models.Model):
    PLATFORMS = [("instagram", "Instagram"), ("facebook", "Facebook")]
    FORMATS = [("post", "Příspěvek"), ("reel", "Reel"), ("story", "Story"), ("event", "Událost")]
    STATUSES = [("draft", "Koncept"), ("scheduled", "Naplánováno"), ("published", "Publikováno")]

    brand = models.ForeignKey(BrandProfile, on_delete=models.CASCADE, related_name="posts")
    campaign = models.ForeignKey(
        "Campaign", on_delete=models.CASCADE, null=True, blank=True, related_name="posts"
    )
    platform = models.CharField("Platforma", max_length=20, choices=PLATFORMS, default="instagram")
    format = models.CharField("Formát", max_length=20, choices=FORMATS, default="post")
    topic = models.CharField("Téma", max_length=200)
    text = models.TextField("Text")
    hashtags = models.TextField("Hashtagy", blank=True)
    photo_idea = models.TextField("Návrh fotky", blank=True)
    publish_date = models.DateTimeField("Datum zveřejnění", null=True, blank=True)
    status = models.CharField("Stav", max_length=20, choices=STATUSES, default="draft")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Příspěvek"
        verbose_name_plural = "Příspěvky"

    def __str__(self):
        return f"{self.brand.name}: {self.topic}"


class Task(models.Model):
    brand = models.ForeignKey(BrandProfile, on_delete=models.CASCADE, related_name="tasks")
    post = models.ForeignKey(Post, on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks")
    text = models.CharField("Úkol", max_length=300)
    due_date = models.DateField("Termín", null=True, blank=True)
    done = models.BooleanField("Hotovo", default=False)

    class Meta:
        verbose_name = "Úkol"
        verbose_name_plural = "Úkoly"

    def __str__(self):
        return self.text

class Campaign(models.Model):
    STATUSES = [("draft", "Koncept"), ("generated", "Vygenerováno"), ("running", "Běží"), ("done", "Hotovo")]

    brand = models.ForeignKey(BrandProfile, on_delete=models.CASCADE, related_name="campaigns")
    name = models.CharField("Název", max_length=200)
    goal = models.TextField("Cíl")
    strategy = models.TextField("Strategie", blank=True)
    start_date = models.DateField("Začátek")
    end_date = models.DateField("Konec")
    status = models.CharField("Stav", max_length=20, choices=STATUSES, default="draft")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Kampaň"
        verbose_name_plural = "Kampaně"

    def __str__(self):
        return self.name