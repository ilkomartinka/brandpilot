from datetime import datetime, time, timedelta
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from .ai import generate_campaign, generate_post
from .forms import BrandProfileForm, CampaignForm, PostForm, TaskForm
from .models import BrandProfile, Campaign, Post, Task
from django.db.models import F
from django.views.decorators.http import require_POST
from django.utils.dateparse import parse_date

def signup_view(request):
    if request.user.is_authenticated:
        return redirect("generate")

    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("generate")

    return render(request, "registration/signup.html", {"form": form})


def home_view(request):
    """Adresa "/": nepřihlášený uvidí úvodní stránku, přihlášený generátor příspěvků."""
    if not request.user.is_authenticated:
        return render(request, "core/landing.html")
    return generate_view(request)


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




@login_required
def campaign_list_view(request):
    campaigns = Campaign.objects.filter(brand__owner=request.user).select_related("brand")
    return render(request, "core/campaign_list.html", {"campaigns": campaigns})


@login_required
def campaign_detail_view(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk, brand__owner=request.user)
    posts = campaign.posts.order_by("publish_date").prefetch_related("tasks")
    return render(request, "core/campaign_detail.html", {"campaign": campaign, "posts": posts})


@login_required
def campaign_create_view(request):
    form = CampaignForm(request.user, request.POST or None)
    error = None

    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        try:
            data = generate_campaign(d["brand"], d["goal"], d["start_date"], d["days"], d["posts_count"])
            campaign = save_campaign(d, data)
        except Exception as e:
            error = f"Generování selhalo: {e}"
        else:
            return redirect("campaign_detail", pk=campaign.pk)

    return render(request, "core/campaign_form.html", {"form": form, "error": error})


def save_campaign(d, data):
    """Uloží kampaň a její příspěvky z odpovědi AI. Buď se uloží všechno, nebo nic."""
    platforms = dict(Post.PLATFORMS)
    formats = dict(Post.FORMATS)
    start = d["start_date"]

    with transaction.atomic():
        campaign = Campaign.objects.create(
            brand=d["brand"],
            name=data.get("name") or d["goal"][:200],
            goal=d["goal"],
            strategy=data.get("strategy", ""),
            start_date=start,
            end_date=start + timedelta(days=d["days"] - 1),
            status="generated",
        )
        for item in data.get("posts", []):
            # AI nemusí vrátit přesně to, co chceme, proto hodnoty kontrolujeme
            try:
                day = int(item.get("day", 0))
            except (TypeError, ValueError):
                day = 0
            day = max(0, min(day, d["days"] - 1))
            publish_date = timezone.make_aware(datetime.combine(start + timedelta(days=day), time(10, 0)))

            hashtags = item.get("hashtags", [])
            if isinstance(hashtags, list):
                hashtags = " ".join(hashtags)

            post = Post.objects.create(
                brand=d["brand"],
                campaign=campaign,
                platform=item.get("platform") if item.get("platform") in platforms else "instagram",
                format=item.get("format") if item.get("format") in formats else "post",
                topic=(item.get("topic") or "Příspěvek")[:200],
                text=item.get("text", ""),
                hashtags=hashtags,
                photo_idea=item.get("photo_idea", ""),
                publish_date=publish_date,
                status="scheduled",
            )
            if item.get("task"):
                Task.objects.create(
                    brand=d["brand"],
                    post=post,
                    text=item["task"][:300],
                    due_date=publish_date.date() - timedelta(days=1),
                )
    return campaign



@login_required
def calendar_view(request):
    return render(request, "core/calendar.html")


@login_required
def calendar_events_view(request):
    """Vrátí příspěvky přihlášeného uživatele jako JSON pro FullCalendar."""
    posts = Post.objects.filter(brand__owner=request.user, publish_date__isnull=False).select_related("brand")

    # FullCalendar posílá rozsah zobrazeného měsíce, načteme jen ten
    start = parse_datetime(request.GET.get("start", ""))
    end = parse_datetime(request.GET.get("end", ""))
    if start:
        posts = posts.filter(publish_date__gte=start)
    if end:
        posts = posts.filter(publish_date__lt=end)

    colors = {"instagram": "#db2777", "facebook": "#2563eb"}
    events = []
    for p in posts:
        event = {
            "id": p.pk,
            "title": f"{p.brand.name}: {p.topic}",
            "start": p.publish_date.isoformat(),
            "color": colors.get(p.platform, "#7c3aed"),
            "url": reverse("post_edit", args=[p.pk]),  # kliknutí otevře úpravu příspěvku
        }
        events.append(event)

    return JsonResponse(events, safe=False)

@login_required
@require_POST
def calendar_move_view(request, pk):
    """Drag & drop v kalendáři: přesune příspěvek na nový den (čas zůstane stejný)."""
    post = get_object_or_404(Post, pk=pk, brand__owner=request.user)
    new_date = parse_date(request.POST.get("date", ""))
    if not new_date or not post.publish_date:
        return JsonResponse({"ok": False, "error": "Neplatné datum"}, status=400)

    old = timezone.localtime(post.publish_date)
    post.publish_date = timezone.make_aware(datetime.combine(new_date, old.time()))
    post.save(update_fields=["publish_date"])

    # Úkoly k příspěvku (např. "nafotit den předem") posuneme o stejný počet dní
    shift = new_date - old.date()
    for task in post.tasks.filter(due_date__isnull=False):
        task.due_date += shift
        task.save(update_fields=["due_date"])

    return JsonResponse({"ok": True})


@login_required
def task_list_view(request):
    tasks = (
        Task.objects.filter(brand__owner=request.user)
        .select_related("brand")
        .order_by("done", F("due_date").asc(nulls_last=True), "-id")
    )
    form = TaskForm(request.user)
    return render(request, "core/task_list.html", {"tasks": tasks, "form": form})


@login_required
@require_POST
def task_add_view(request):
    form = TaskForm(request.user, request.POST)
    if not form.is_valid():
        return HttpResponse("Úkol se nepodařilo uložit.", status=400)
    task = form.save()
    # HTMX vloží vrácený řádek na začátek seznamu
    return render(request, "core/task_item.html", {"task": task})


@login_required
@require_POST
def task_toggle_view(request, pk):
    task = get_object_or_404(Task, pk=pk, brand__owner=request.user)
    task.done = not task.done
    task.save(update_fields=["done"])
    return render(request, "core/task_item.html", {"task": task})


@login_required
@require_POST
def task_delete_view(request, pk):
    task = get_object_or_404(Task, pk=pk, brand__owner=request.user)
    task.delete()
    # Prázdná odpověď = HTMX řádek nahradí ničím, tj. zmizí
    return HttpResponse("")


def post_back_url(post):
    """Kam se vrátit po úpravě/smazání: do kampaně, nebo na seznam příspěvků."""
    if post.campaign_id:
        return reverse("campaign_detail", args=[post.campaign_id])
    return reverse("post_list")


@login_required
def post_list_view(request):
    posts = (
        Post.objects.filter(brand__owner=request.user)
        .select_related("brand", "campaign")
        .order_by(F("publish_date").desc(nulls_first=True), "-id")
    )
    return render(request, "core/post_list.html", {"posts": posts})


@login_required
def post_edit_view(request, pk):
    post = get_object_or_404(Post, pk=pk, brand__owner=request.user)
    form = PostForm(request.POST or None, instance=post)

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect(post_back_url(post))

    return render(request, "core/post_form.html", {"form": form, "post": post, "back_url": post_back_url(post)})


@login_required
@require_POST
def post_copy_view(request, pk):
    post = get_object_or_404(Post, pk=pk, brand__owner=request.user)

    # Trik Djanga: když objektu smažeme pk a uložíme ho, vznikne nový řádek v databázi
    post.pk = None
    post._state.adding = True
    post.topic = f"{post.topic} (kopie)"[:200]
    post.status = "draft"
    post.save()

    # Kopii rovnou otevřeme k úpravě, ať jí jde změnit datum a text
    return redirect("post_edit", pk=post.pk)


@login_required
@require_POST
def post_delete_view(request, pk):
    post = get_object_or_404(Post, pk=pk, brand__owner=request.user)
    back_url = post_back_url(post)
    post.delete()  # úkoly k příspěvku zůstanou, jen se odpojí (on_delete=SET_NULL)
    return redirect(back_url)

