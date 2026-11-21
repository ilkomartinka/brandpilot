from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render

from .ai import generate_post
from .forms import BrandProfileForm
from .models import BrandProfile, Post, Task


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("generate")

    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("generate")

    return render(request, "registration/signup.html", {"form": form})


@login_required
def generate_view(request):
    brands = BrandProfile.objects.filter(owner=request.user)
    context = {"brands": brands, "result": None, "error": None, "topic": ""}

    if request.method == "POST":
        brand = get_object_or_404(BrandProfile, pk=request.POST.get("brand"), owner=request.user)
        topic = request.POST.get("topic", "").strip()
        context.update({"topic": topic, "selected_brand": brand.pk})

        if not topic:
            context["error"] = "Zadej téma příspěvku."
        else:
            try:
                data = generate_post(brand, topic)
            except Exception as e:
                context["error"] = f"Generování selhalo: {e}"
            else:
                hashtags = data.get("hashtags", [])
                if isinstance(hashtags, list):
                    hashtags = " ".join(hashtags)
                post = Post.objects.create(
                    brand=brand,
                    topic=topic,
                    text=data.get("text", ""),
                    hashtags=hashtags,
                    photo_idea=data.get("photo_idea", ""),
                )
                if data.get("task"):
                    Task.objects.create(brand=brand, post=post, text=data["task"])
                context["result"] = {"post": post, "task": data.get("task"), "demo": data.get("demo")}

    return render(request, "core/generate.html", context)
@login_required
def brand_list_view(request):
    brands = BrandProfile.objects.filter(owner=request.user)
    return render(request, "core/brand_list.html", {"brands": brands})


@login_required
def brand_form_view(request, pk=None):
    brand = get_object_or_404(BrandProfile, pk=pk, owner=request.user) if pk else None
    form = BrandProfileForm(request.POST or None, instance=brand)

    if request.method == "POST" and form.is_valid():
        brand = form.save(commit=False)
        brand.owner = request.user
        brand.save()
        return redirect("brand_list")

    return render(request, "core/brand_form.html", {"form": form, "brand": brand})