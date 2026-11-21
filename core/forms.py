from django import forms

from .models import BrandProfile


class BrandProfileForm(forms.ModelForm):
    class Meta:
        model = BrandProfile
        fields = ["name", "business_type", "description", "target_audience", "tone", "visual_motifs"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Co podnik nabízí a čím je výjimečný"}),
            "target_audience": forms.Textarea(attrs={"rows": 2, "placeholder": "např. studenti a mladí profesionálové"}),
            "tone": forms.TextInput(attrs={"placeholder": "např. neformální, přátelský"}),
            "visual_motifs": forms.TextInput(attrs={"placeholder": "např. pastelové barvy, latte art"}),
        }