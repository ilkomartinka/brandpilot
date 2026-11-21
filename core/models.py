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