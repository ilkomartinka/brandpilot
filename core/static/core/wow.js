// ============================================================
// BrandPilot – interaktivní efekty (wow.js)
// Čistý JavaScript bez knihoven. Načítá se v base.html.
// ============================================================

const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// --- 1) Záře a mřížka za myší ---
const glow = document.querySelector(".cursor-glow");
let mouseX = innerWidth / 2, mouseY = innerHeight / 3, glowX = mouseX, glowY = mouseY;

document.addEventListener("mousemove", function (e) {
  mouseX = e.clientX;
  mouseY = e.clientY;
  document.body.style.setProperty("--mx", mouseX + "px");
  document.body.style.setProperty("--my", mouseY + "px");
});

function moveGlow() {
  // záře se k myši "doplazí" – pokaždé urazí 8 % vzdálenosti
  glowX += (mouseX - glowX) * 0.08;
  glowY += (mouseY - glowY) * 0.08;
  if (glow) glow.style.transform = `translate(${glowX}px, ${glowY}px)`;
  requestAnimationFrame(moveGlow);
}
if (!calm) moveGlow();

// --- 2) Karty: světlo pod kurzorem a 3D náklon ---
document.addEventListener("mousemove", function (e) {
  const card = e.target.closest(".card");
  if (!card) return;
  const r = card.getBoundingClientRect();
  card.style.setProperty("--x", e.clientX - r.left + "px");
  card.style.setProperty("--y", e.clientY - r.top + "px");

  if (card.classList.contains("tilt") && !calm) {
    const rx = ((e.clientY - r.top) / r.height - 0.5) * -8;  // max ±4°
    const ry = ((e.clientX - r.left) / r.width - 0.5) * 8;
    card.style.transform = `perspective(900px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-4px)`;
  }
});
document.addEventListener("mouseout", function (e) {
  const card = e.target.closest(".tilt");
  if (card && !card.contains(e.relatedTarget)) card.style.transform = "";
});

// --- 3) Postupné objevování karet ---
const observer = new IntersectionObserver(function (entries) {
  entries.forEach(function (entry) {
    if (entry.isIntersecting) {
      entry.target.classList.add("in");
      observer.unobserve(entry.target);
    }
  });
}, { threshold: 0.1 });

function setupReveal(root) {
  root.querySelectorAll(".card, .reveal").forEach(function (el, i) {
    if (el.classList.contains("in")) return;
    el.classList.add("reveal");
    el.style.transitionDelay = Math.min(i, 8) * 70 + "ms";  // každá další o kousek později
    observer.observe(el);
  });
  root.querySelectorAll(".card-hover").forEach(function (el) { el.classList.add("tilt"); });
}

// --- 4) Vlnka po kliknutí na hlavní tlačítko ---
document.addEventListener("click", function (e) {
  const btn = e.target.closest(".btn-primary");
  if (!btn) return;
  const r = btn.getBoundingClientRect();
  const size = Math.max(r.width, r.height);
  const wave = document.createElement("span");
  wave.className = "ripple";
  wave.style.cssText = `width:${size}px;height:${size}px;left:${e.clientX - r.left - size / 2}px;top:${e.clientY - r.top - size / 2}px`;
  btn.appendChild(wave);
  setTimeout(function () { wave.remove(); }, 600);
});

// --- 5) Konfety: confetti(x, y) vystřelí barevné kousky z bodu x, y ---
function confetti(x, y, count = 40) {
  if (calm) return;
  const colors = ["#8b5cf6", "#d946ef", "#22d3ee", "#f0abfc", "#facc15"];
  for (let i = 0; i < count; i++) {
    const piece = document.createElement("span");
    const size = 6 + Math.random() * 6;
    piece.style.cssText = `position:fixed;left:${x}px;top:${y}px;width:${size}px;height:${size * 0.6}px;
      background:${colors[i % colors.length]};border-radius:2px;pointer-events:none;z-index:9999`;
    document.body.appendChild(piece);

    const angle = Math.random() * Math.PI * 2;
    const speed = 80 + Math.random() * 160;
    piece.animate([
      { transform: "translate(0,0) rotate(0)", opacity: 1 },
      { transform: `translate(${Math.cos(angle) * speed}px, ${Math.sin(angle) * speed + 120}px) rotate(${Math.random() * 720}deg)`, opacity: 0 },
    ], { duration: 900 + Math.random() * 600, easing: "cubic-bezier(.2,.8,.4,1)" })
      .onfinish = function () { piece.remove(); };
  }
}
window.confetti = confetti;  // aby ho mohly volat i jiné skripty (kalendář)

// --- 6) Psací stroj: text v prvku s data-typewriter se "napíše" ---
function typewriter(el) {
  const text = el.textContent.trim();
  if (calm) return;
  el.textContent = "";
  el.classList.add("typing");
  let i = 0;
  const timer = setInterval(function () {
    el.textContent = text.slice(0, ++i);
    if (i >= text.length) { clearInterval(timer); el.classList.remove("typing"); }
  }, 14);
}

// --- 7) Měnící se slova (přihlášení): data-words="kavárny|salony|studia" ---
function rotateWords(el) {
  const words = el.dataset.words.split("|");
  // začínáme posledním slovem, které je v HTML napsané natvrdo
  let w = words.length - 1, i = words[w].length, deleting = true, pause = 25;
  if (calm) return;
  setInterval(function () {
    if (pause > 0) { pause--; return; }            // chvíli nech slovo zobrazené
    if (deleting) {
      i--;
      if (i === 0) { deleting = false; w = (w + 1) % words.length; }
    } else {
      i++;
      if (i === words[w].length) { deleting = true; pause = 20; }
    }
    el.textContent = words[w].slice(0, i) || "\u00a0";
  }, 70);
}

// --- 8) Formuláře s AI: animace "AI přemýšlí" ---
document.addEventListener("submit", function (e) {
  const form = e.target;
  if (!form.matches("[data-ai-form]")) return;
  const btn = form.querySelector("button");
  btn.disabled = true;
  btn.innerHTML = 'AI přemýšlí<span class="dots"><span>.</span><span>.</span><span>.</span></span>';
  const skeleton = document.getElementById("ai-skeleton");
  if (skeleton) skeleton.classList.remove("hidden");
});

// --- 9) Úkoly: konfety po odškrtnutí ---
document.addEventListener("change", function (e) {
  if (e.target.matches("#task-list input[type=checkbox]") && e.target.checked) {
    const r = e.target.getBoundingClientRect();
    confetti(r.left + r.width / 2, r.top + r.height / 2, 30);
  }
});

// --- 10) Přepínání světlého a tmavého režimu ---
// Třída "dark" na <html> zapne všechny styly dark:... z Tailwindu. Volbu si pamatujeme v localStorage.
function toggleTheme() {
  const dark = document.documentElement.classList.toggle("dark");
  localStorage.setItem("theme", dark ? "dark" : "light");
}
window.toggleTheme = toggleTheme;

// --- Spuštění po načtení stránky ---
setupReveal(document);
document.querySelectorAll("[data-typewriter]").forEach(typewriter);
document.querySelectorAll("[data-words]").forEach(rotateWords);
document.querySelectorAll("[data-confetti]").forEach(function (el) {
  const r = el.getBoundingClientRect();
  setTimeout(function () { confetti(r.left + r.width / 2, r.top + 40, 70); }, 300);
});

// Po HTMX změně (např. nový úkol) nastavit efekty i na nové prvky
document.body.addEventListener("htmx:afterSwap", function (e) { setupReveal(e.detail.target); });
