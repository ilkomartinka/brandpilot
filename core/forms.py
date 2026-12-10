from django import forms
from django.utils import timezone
from .models import BrandProfile, Post, Task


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


class CampaignForm(forms.Form):
    DAYS = [(7, "1 týden"), (14, "2 týdny"), (30, "1 měsíc")]

    brand = forms.ModelChoiceField(label="Značka", queryset=BrandProfile.objects.none())
    goal = forms.CharField(
        label="Obchodní cíl",
        widget=forms.Textarea(attrs={"rows": 2, "placeholder": "např. víc lidí na víkendové brunche"}),
    )
    start_date = forms.DateField(label="Začátek kampaně", widget=forms.DateInput(attrs={"type": "date"}))
    days = forms.TypedChoiceField(label="Délka", choices=DAYS, coerce=int, initial=14)
    posts_count = forms.IntegerField(label="Počet příspěvků", min_value=3, max_value=10, initial=5)

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["brand"].queryset = BrandProfile.objects.filter(owner=user)

    def clean_start_date(self):
        start_date = self.cleaned_data["start_date"]
        if start_date < timezone.localdate():
            raise forms.ValidationError("Kampaň nemůže začínat v minulosti.")
        return start_date

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["brand", "text", "due_date"]
        widgets = {
            "text": forms.TextInput(attrs={"placeholder": "např. nafotit latte art na páteční post"}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }
        labels = {"brand": "Značka"}

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # V nabídce jen značky přihlášeného uživatele
        self.fields["brand"].queryset = BrandProfile.objects.filter(owner=user)

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["platform", "format", "topic", "text", "hashtags", "photo_idea", "publish_date", "status"]
        widgets = {
            "text": forms.Textarea(attrs={"rows": 6}),
            "hashtags": forms.TextInput(),
            "photo_idea": forms.Textarea(attrs={"rows": 2}),
            # Prohlížeč ukáže výběr data a času; format musí odpovídat tomu, co input čeká
            "publish_date": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }
