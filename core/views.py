from django.shortcuts import get_object_or_404, render

from .ai import generate_post
from .models import BrandProfile, Post, Task


def generate_view(request):
    brands = BrandProfile.objects.all()
    context = {"brands": brands, "result": None, "error": None, "topic": ""}

    if request.method == "POST":
        brand = get_object_or_404(BrandProfile, pk=request.POST.get("brand"))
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