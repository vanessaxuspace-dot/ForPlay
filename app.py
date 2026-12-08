from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

CATEGORIES = [
    {"id": "all", "label": "全部"},
    {"id": "indoor", "label": "室内"},
    {"id": "outdoor", "label": "户外"},
    {"id": "creative", "label": "创意"},
    {"id": "group", "label": "多人"},
]

IDEAS = [
    {"id": "color-hunt", "title": "颜色寻宝", "category": "indoor", "duration": 10, "description": "选一种颜色，在房间里找到五件这个颜色的物品。轮流出题，看看谁找得最快。", "materials": ["无需道具"]},
    {"id": "silent-charades", "title": "无声猜词", "category": "indoor", "duration": 15, "description": "轮流用动作描述一个动物、职业或电影，其他人只能靠观察来猜。", "materials": ["纸条（可选）"]},
    {"id": "desk-treasure", "title": "桌面寻宝", "category": "indoor", "duration": 15, "description": "一人藏起一件小物品，用“冷了、暖了、热了”提示寻找者。", "materials": ["一件小物品"]},
    {"id": "nature-bingo", "title": "自然观察宾果", "category": "outdoor", "duration": 25, "description": "散步时寻找不同形状的叶子、鸟、云朵或石头。每发现一种就记下来。", "materials": ["纸和笔（可选）"]},
    {"id": "photo-hunt", "title": "主题拍照", "category": "outdoor", "duration": 20, "description": "选一个主题，例如圆形或有趣的影子，沿路拍下三张符合主题的照片。", "materials": ["手机或相机（可选）"]},
    {"id": "shadow-copy", "title": "影子模仿", "category": "outdoor", "duration": 10, "description": "一人摆出简单姿势，另一人模仿地上的影子。轮流当领队。", "materials": ["阳光"]},
    {"id": "one-minute-doodle", "title": "一分钟涂鸦", "category": "creative", "duration": 10, "description": "设定一分钟，画出一只会飞的动物。时间到了以后，给作品起个名字。", "materials": ["纸和笔"]},
    {"id": "paper-airplane", "title": "纸飞机试飞", "category": "creative", "duration": 15, "description": "每人折一架纸飞机，试试哪种折法飞得最远或停留最久。", "materials": ["废纸"]},
    {"id": "story-chain", "title": "故事接龙", "category": "creative", "duration": 15, "description": "每人轮流说一句话，一起编一个有开头、转折和结尾的小故事。", "materials": ["无需道具"]},
    {"id": "twenty-questions", "title": "二十个问题", "category": "group", "duration": 15, "description": "一人想一个物品，其他人最多问二十个只能回答“是”或“不是”的问题。", "materials": ["无需道具"]},
    {"id": "word-chain", "title": "主题词语接龙", "category": "group", "duration": 10, "description": "选一个主题，例如食物。每人说一个相关词，不能重复，也不能停太久。", "materials": ["无需道具"]},
    {"id": "rhythm-pass", "title": "节奏传递", "category": "group", "duration": 10, "description": "一人拍出两三下节奏，下一人重复后再加一个动作，看看大家能记到多长。", "materials": ["无需道具"]},
]

CATEGORY_IDS = {category["id"] for category in CATEGORIES}

PAGE = r"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f6f4ef">
  <title>ForPlay · 随机游玩点子</title>
  <style>
:root {
  color-scheme: light;
  --ink: #1b2b23;
  --muted: #66736b;
  --paper: #f6f4ef;
  --card: #fffefa;
  --green: #214d3b;
  --orange: #f1a36d;
  --line: #e8e5dc;
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

* {
  box-sizing: border-box;
}

body {
  min-width: 320px;
  min-height: 100vh;
  margin: 0;
  color: var(--ink);
  background:
    radial-gradient(circle at 11% 20%, rgba(241, 163, 109, 0.13), transparent 18rem),
    radial-gradient(circle at 88% 45%, rgba(118, 163, 126, 0.12), transparent 20rem),
    var(--paper);
}

button {
  font: inherit;
}

.page-shell {
  width: min(100% - 36px, 780px);
  margin: 0 auto;
  padding: 32px 0 28px;
}

.hero {
  position: relative;
  padding: 12px 12px 30px;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  color: var(--green);
  font-size: 15px;
  font-weight: 800;
  letter-spacing: -0.03em;
  text-decoration: none;
}

.brand-mark {
  display: grid;
  width: 30px;
  height: 30px;
  place-items: center;
  border-radius: 10px;
  color: var(--card);
  background: var(--green);
  font-size: 18px;
}

.eyebrow,
.section-label,
.idea-kicker {
  margin: 0;
  color: #ba744a;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.15em;
  text-transform: uppercase;
}

.eyebrow {
  margin-top: 38px;
}

h1 {
  max-width: 540px;
  margin: 11px 0 12px;
  font-size: clamp(48px, 9vw, 76px);
  font-weight: 800;
  letter-spacing: -0.075em;
  line-height: 0.98;
}

h1 span {
  color: var(--green);
}

.intro {
  max-width: 420px;
  margin: 0;
  color: var(--muted);
  font-size: 16px;
  line-height: 1.65;
}

.picker {
  padding: 30px;
  border: 1px solid rgba(36, 60, 45, 0.08);
  border-radius: 24px;
  background: rgba(255, 254, 250, 0.9);
  box-shadow: 0 24px 70px rgba(34, 48, 38, 0.08);
}

.picker-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 22px;
}

.picker-heading h2 {
  margin: 6px 0 0;
  font-size: 24px;
  letter-spacing: -0.04em;
}

.sparkle {
  display: grid;
  width: 44px;
  height: 44px;
  place-items: center;
  border-radius: 15px;
  color: #a45e36;
  background: #fbebdf;
  font-size: 22px;
}

.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 17px;
}

.filter {
  padding: 9px 14px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: #59675e;
  background: transparent;
  cursor: pointer;
  transition: background 150ms ease, color 150ms ease, border-color 150ms ease;
}

.filter:hover {
  border-color: #a6b9a8;
}

.filter.is-active {
  border-color: var(--green);
  color: white;
  background: var(--green);
}

.filter:focus-visible,
.pick-button:focus-visible,
.brand:focus-visible {
  outline: 3px solid var(--orange);
  outline-offset: 3px;
}

.idea-card {
  min-height: 265px;
  padding: 24px;
  border: 1px solid #e9e8dd;
  border-radius: 18px;
  background:
    radial-gradient(circle at 92% 6%, rgba(233, 191, 148, 0.18), transparent 12rem),
    #fbfaf4;
}

.card-topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.category-tag {
  display: inline-flex;
  align-items: center;
  min-height: 28px;
  padding: 5px 10px;
  border-radius: 999px;
  color: #37634d;
  background: #e5efe6;
  font-size: 12px;
  font-weight: 750;
}

.duration {
  color: #68746b;
  font-size: 13px;
}

.idea-copy {
  padding: 28px 0 22px;
}

.idea-kicker {
  color: #a2a398;
  font-size: 10px;
}

.idea-copy h3 {
  margin: 7px 0 9px;
  font-size: clamp(25px, 5vw, 34px);
  letter-spacing: -0.055em;
}

.idea-description {
  max-width: 560px;
  margin: 0;
  color: #637066;
  font-size: 15px;
  line-height: 1.75;
}

.materials-row {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding-top: 16px;
  border-top: 1px solid var(--line);
}

.materials-label {
  padding-top: 4px;
  color: #8b9188;
  font-size: 12px;
  font-weight: 700;
}

.materials {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.material-chip {
  padding: 4px 9px;
  border: 1px solid #ebe9e0;
  border-radius: 999px;
  color: #536057;
  background: white;
  font-size: 12px;
}

.pick-button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  width: 100%;
  min-height: 58px;
  margin-top: 14px;
  border: 0;
  border-radius: 15px;
  color: white;
  background: var(--green);
  box-shadow: 0 9px 22px rgba(33, 77, 59, 0.17);
  cursor: pointer;
  font-size: 15px;
  font-weight: 750;
  transition: transform 150ms ease, background 150ms ease;
}

.pick-button:hover {
  transform: translateY(-2px);
  background: #183e2e;
}

.pick-button:active {
  transform: translateY(0);
}

.button-arrow {
  margin-left: auto;
  padding-right: 18px;
  color: #b8d3bc;
  font-size: 18px;
}

.pick-button > span:first-child {
  margin-left: auto;
  color: #f2b184;
}

.idea-count {
  min-height: 18px;
  margin: 12px 0 0;
  color: #8b9188;
  font-size: 12px;
  text-align: center;
}

.footer {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 9px;
  padding: 25px 8px 0;
  color: #8b9188;
  font-size: 12px;
  text-align: center;
}

.footer-dot {
  color: #d19971;
}

@media (max-width: 560px) {
  .page-shell {
    width: min(100% - 24px, 780px);
    padding-top: 18px;
  }

  .hero {
    padding: 8px 5px 24px;
  }

  .eyebrow {
    margin-top: 30px;
  }

  .picker {
    padding: 19px;
    border-radius: 20px;
  }

  .idea-card {
    min-height: 285px;
    padding: 19px;
  }

  .footer {
    padding-top: 20px;
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    scroll-behavior: auto !important;
    transition-duration: 0.01ms !important;
  }
}

  </style>
</head>
<body>
  <main class="page-shell">
    <header class="hero">
      <a class="brand" href="/" aria-label="ForPlay 首页">
        <span class="brand-mark" aria-hidden="true">✳</span>
        <span>ForPlay</span>
      </a>
      <p class="eyebrow">PLAY IDEA PICKER</p>
      <h1>一起玩点<br><span>什么？</span></h1>
      <p class="intro">选个分类，抽一条轻松的活动灵感。准备好就开始。</p>
    </header>

    <section class="picker" aria-labelledby="picker-title">
      <div class="picker-heading">
        <div>
          <p class="section-label">今日灵感</p>
          <h2 id="picker-title">挑一个开始</h2>
        </div>
        <span class="sparkle" aria-hidden="true">✦</span>
      </div>

      <div class="filters" role="group" aria-label="活动分类">
        {% for category in categories %}
        <button class="filter{% if loop.first %} is-active{% endif %}"
                type="button"
                data-category="{{ category.id }}"
                aria-pressed="{{ 'true' if loop.first else 'false' }}">
          {{ category.label }}
        </button>
        {% endfor %}
      </div>

      <article class="idea-card" aria-live="polite" aria-atomic="true">
        <div class="card-topline">
          <span id="idea-category" class="category-tag">准备中</span>
          <span class="duration"><span aria-hidden="true">◷</span> <span id="idea-duration">--</span> 分钟</span>
        </div>
        <div class="idea-copy">
          <p class="idea-kicker">随机活动</p>
          <h3 id="idea-title">正在挑选灵感…</h3>
          <p id="idea-description" class="idea-description">按下按钮，看看今天适合玩什么。</p>
        </div>
        <div class="materials-row">
          <span class="materials-label">准备</span>
          <div id="idea-materials" class="materials"></div>
        </div>
      </article>

      <button id="pick-button" class="pick-button" type="button">
        <span aria-hidden="true">✦</span>
        <span>抽一个点子</span>
        <span class="button-arrow" aria-hidden="true">↗</span>
      </button>
      <p id="idea-count" class="idea-count" aria-live="polite"></p>
    </section>

    <footer class="footer">
      <span>小小的灵感，也能开启一段好时光。</span>
      <span class="footer-dot" aria-hidden="true">•</span>
      <span>不需要完美计划，开始就好。</span>
    </footer>
  </main>

  <script id="ideas-data" type="application/json">{{ ideas|tojson }}</script>
  <script>
(function () {
  const ideas = JSON.parse(document.getElementById("ideas-data").textContent);
  const filterButtons = Array.from(document.querySelectorAll(".filter"));
  const categoryLabels = {};

  filterButtons.forEach(function (button) {
    categoryLabels[button.dataset.category] = button.textContent.trim();
  });

  const title = document.getElementById("idea-title");
  const category = document.getElementById("idea-category");
  const duration = document.getElementById("idea-duration");
  const description = document.getElementById("idea-description");
  const materials = document.getElementById("idea-materials");
  const count = document.getElementById("idea-count");
  const pickButton = document.getElementById("pick-button");

  let activeCategory = "all";
  let currentIdea = null;
  let drawPile = [];

  function visibleIdeas() {
    return ideas.filter(function (idea) {
      return activeCategory === "all" || idea.category === activeCategory;
    });
  }

  function refillDrawPile() {
    drawPile = visibleIdeas().filter(function (idea) {
      return !currentIdea || idea.id !== currentIdea.id;
    });

    if (drawPile.length === 0) {
      drawPile = visibleIdeas().slice();
    }

    for (let index = drawPile.length - 1; index > 0; index -= 1) {
      const otherIndex = Math.floor(Math.random() * (index + 1));
      const temporary = drawPile[index];
      drawPile[index] = drawPile[otherIndex];
      drawPile[otherIndex] = temporary;
    }
  }

  function showIdea(idea) {
    currentIdea = idea;
    title.textContent = idea.title;
    category.textContent = categoryLabels[idea.category];
    duration.textContent = String(idea.duration);
    description.textContent = idea.description;
    materials.replaceChildren();

    idea.materials.forEach(function (material) {
      const chip = document.createElement("span");
      chip.className = "material-chip";
      chip.textContent = material;
      materials.appendChild(chip);
    });

    count.textContent = "当前分类有 " + visibleIdeas().length + " 个点子，抽取不会连续重复。";
  }

  function pickIdea() {
    if (drawPile.length === 0) {
      refillDrawPile();
    }

    const nextIdea = drawPile.pop();
    if (nextIdea) {
      showIdea(nextIdea);
    }
  }

  filterButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      activeCategory = button.dataset.category;
      filterButtons.forEach(function (candidate) {
        const selected = candidate === button;
        candidate.classList.toggle("is-active", selected);
        candidate.setAttribute("aria-pressed", String(selected));
      });
      drawPile = [];
      pickIdea();
    });
  });

  pickButton.addEventListener("click", pickIdea);
  pickIdea();
}());

  </script>
</body>
</html>
"""

@app.get("/")
def home():
    return render_template_string(PAGE, ideas=IDEAS, categories=CATEGORIES)


@app.get("/api/ideas")
def list_ideas():
    category = request.args.get("category", "all")
    if category not in CATEGORY_IDS:
        return jsonify({"error": "Unknown category"}), 400

    matching_ideas = [
        idea for idea in IDEAS if category == "all" or idea["category"] == category
    ]
    return jsonify({"category": category, "count": len(matching_ideas), "ideas": matching_ideas})


@app.get("/healthz")
def healthcheck():
    return jsonify({"status": "ok"})
