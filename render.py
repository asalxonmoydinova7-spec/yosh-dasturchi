"""Dars matnini (Markdown) HTML ga aylantiriş.

Oddiy Markdown'dan taşqari quyidagi kengaytmalar qōllab-quvvatlanadi:

    :::tabs                 — bir neçta tildagi kod (```python, ```scratch, ```cpp, ```javascript)
    :::note Sarlavha        — eslatma (şuningdek :::tip, :::warning)
    :::quiz                 — test: "? savol", "- notōḡri", "+ tōḡri", "> izoh"
    ::: widget nomi         — interaktiv animatsiya (static/js/widgets.js)
    ```python-run           — brauzerda işga tuşiriladigan Python kodi
    ```scratch              — Scratch bloklari: "turkum: matn", içkari suriş 2 bōş joy
    ```mermaid              — Mermaid blok-sxema (brauzerda çiziladi)
    ```cpp / ```javascript  — tōliq dasturlar tahrirlanadi va işga tuşiriladi (static/js/code-runner.js)
"""

import html
import json
import re

import markdown

TAB_LABELS = {
    "python": ("Python", "🐍"),
    "python-run": ("Python", "🐍"),
    "scratch": ("Scratch", "🧩"),
    "cpp": ("C++", "⚙️"),
    "javascript": ("JavaScript", "🟨"),
    "text": ("Natija", "🖥️"),
}
SCRATCH_CATEGORIES = {
    "event", "motion", "looks", "sound", "control", "sensing",
    "operators", "variables", "pen", "myblocks",
}
NOTE_ICONS = {"note": "💡", "tip": "🚀", "warning": "⚠️"}
TEXT = {
    "uz": {"run": "▶ Işga tuşiriş", "reset": "Asl kodni qaytariş", "code": "Python kodi", "output": "Natija",
           "cpp_code": "C++ kodi", "stdin": "Kiritiş (cin uçun)", "stdin_hint": "Har bir qiymatni yangi qatorga yoki bōş joy bilan yozing",
           "scratch_run": "Işga tuşiriş", "scratch_stop": "Tōxtatiş", "stage": "Sahna",
           "js_code": "JavaScript kodi", "js_input": "Kiritiş (prompt uçun)",
           "js_input_hint": "Har bir javobni yangi qatorga yozing. Bōş qolsa, brauzer ōzi sōraydi",
           "quiz": "Ōzingizni tekşiring", "loading": "Animatsiya yuklanmoqda…", "anchor": "Bōlimga havola",
           "note": "Eslatma", "tip": "Maslahat", "warning": "Diqqat"},
    "ru": {"run": "▶ Запустить", "reset": "Вернуть исходный код", "code": "Код Python", "output": "Результат",
           "cpp_code": "Код C++", "stdin": "Ввод (для cin)", "stdin_hint": "Каждое значение — с новой строки или через пробел",
           "scratch_run": "Запустить", "scratch_stop": "Стоп", "stage": "Сцена",
           "js_code": "Код JavaScript", "js_input": "Ввод (для prompt)",
           "js_input_hint": "Каждый ответ — с новой строки. Если поле пустое, браузер спросит сам",
           "quiz": "Проверьте себя", "loading": "Анимация загружается…", "anchor": "Ссылка на раздел",
           "note": "Заметка", "tip": "Совет", "warning": "Внимание"},
    "en": {"run": "▶ Run", "reset": "Restore the original code", "code": "Python code", "output": "Output",
           "cpp_code": "C++ code", "stdin": "Input (for cin)", "stdin_hint": "Type each value on a new line or separated by spaces",
           "scratch_run": "Run", "scratch_stop": "Stop", "stage": "Stage",
           "js_code": "JavaScript code", "js_input": "Input (for prompt)",
           "js_input_hint": "Type each answer on a new line. If empty, the browser will ask",
           "quiz": "Check yourself", "loading": "Loading animation…", "anchor": "Link to section",
           "note": "Note", "tip": "Tip", "warning": "Warning"},
}
_lang = "uz"


def _(key):
    return TEXT.get(_lang, TEXT["uz"])[key]

BLOCK_RE = re.compile(r"^:::(\w+)[ \t]*([^\n]*)\n(.*?)^:::[ \t]*$", re.M | re.S)
WIDGET_RE = re.compile(r"^:::[ \t]*widget[ \t]+([\w-]+)[ \t]*$", re.M)
FENCE_RE = re.compile(r"^```([\w+-]*)[^\n]*\n(.*?)^```[ \t]*$", re.M | re.S)
PLACEHOLDER_RE = re.compile(r"<p>(YDBLOCK\d{4})</p>|(YDBLOCK\d{4})")


def inline(text):
    """Bir qatorli matn: `kod`, **qalin** va *kursiv*."""
    escaped = html.escape(text.strip())
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    return re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)


def code_html(language, code):
    language = "python" if language == "python-run" else (language or "text")
    return f'<pre><code class="language-{language}">{html.escape(code.rstrip())}</code></pre>'


def runner_html(code):
    return (
        '<div class="runner" data-runner>'
        '<div class="runner-bar"><span class="runner-lang">🐍 Python</span>'
        '<span class="runner-buttons">'
        f'<button type="button" class="btn btn-run" data-run>{_("run")}</button>'
        f'<button type="button" class="btn btn-ghost" data-reset title="{_("reset")}">↺</button>'
        "</span></div>"
        f'<textarea class="runner-code" spellcheck="false" autocapitalize="off" aria-label="{_("code")}">{html.escape(code.rstrip())}</textarea>'
        '<pre class="runner-output" aria-live="polite" hidden></pre>'
        "</div>"
    )


def cpp_runner_html(code):
    """C++ kodi: tahrirlanadi va onlayn kompilyatorda (static/js/code-runner.js) bajariladi."""
    stdin = (
        '<label class="runner-stdin-wrap"><span class="runner-stdin-label">⌨️ '
        f'{_("stdin")}</span><textarea class="runner-stdin" data-stdin rows="2" spellcheck="false" '
        f'placeholder="{html.escape(_("stdin_hint"))}"></textarea></label>'
        if re.search(r"\bcin\s*>>|\bgetline\s*\(|\bscanf\s*\(", code) else ""
    )
    return (
        '<div class="runner runner-cpp" data-cpp-runner>'
        '<div class="runner-bar"><span class="runner-lang">⚙️ C++</span>'
        '<span class="runner-buttons">'
        f'<button type="button" class="btn btn-run" data-run>{_("run")}</button>'
        f'<button type="button" class="btn btn-ghost" data-reset title="{_("reset")}">↺</button>'
        "</span></div>"
        f'<textarea class="runner-code" spellcheck="false" autocapitalize="off" aria-label="{_("cpp_code")}">{html.escape(code.rstrip())}</textarea>'
        f"{stdin}"
        '<pre class="runner-output" aria-live="polite" hidden></pre>'
        "</div>"
    )


def js_runner_html(code):
    """JavaScript kodi: tahrirlanadi va izolyatsiya qilingan iframe içida (static/js/code-runner.js) bajariladi."""
    prompt_box = (
        '<label class="runner-stdin-wrap"><span class="runner-stdin-label">⌨️ '
        f'{_("js_input")}</span><textarea class="runner-stdin" data-stdin rows="2" spellcheck="false" '
        f'placeholder="{html.escape(_("js_input_hint"))}"></textarea></label>'
        if re.search(r"\bprompt\s*\(", code) else ""
    )
    return (
        '<div class="runner runner-js" data-js-runner>'
        '<div class="runner-bar"><span class="runner-lang">🟨 JavaScript</span>'
        '<span class="runner-buttons">'
        f'<button type="button" class="btn btn-run" data-run>{_("run")}</button>'
        f'<button type="button" class="btn btn-ghost" data-reset title="{_("reset")}">↺</button>'
        "</span></div>"
        f'<textarea class="runner-code" spellcheck="false" autocapitalize="off" aria-label="{_("js_code")}">{html.escape(code.rstrip())}</textarea>'
        f"{prompt_box}"
        '<pre class="runner-output" aria-live="polite" hidden></pre>'
        "</div>"
    )


def is_runnable_js(language, code):
    """Sahifadagi HTML elementlarga (tugma, document…) tayanadigan parçalar va JSON namunalari oddiy kod bōlib qoladi."""
    if language not in {"javascript", "js"}:
        return False
    if re.search(r"\b(document|window)\.|addEventListener|getElementById|querySelector", code):
        return False
    try:
        json.loads(code)
        return False  # bu dastur emas, JSON ma’lumot namunasi
    except ValueError:
        return True


FLAG_SVG = (
    '<svg class="flag-icon" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 1.5v13" stroke="#3d7a17" stroke-width="1.6" '
    'stroke-linecap="round"/><path d="M3.6 2.2c2.8-1.6 4.6 1.4 8.6-.2v6.6c-4 1.6-5.8-1.4-8.6.2z" fill="#4cbf56" stroke="#3d7a17" '
    'stroke-width="1"/></svg>'
)


def scratch_html(code):
    blocks = []
    for raw in code.rstrip().splitlines():
        if not raw.strip():
            continue
        depth = (len(raw) - len(raw.lstrip(" "))) // 2
        category, _sep, text = raw.strip().partition(":")
        category = category.strip().lower()
        if category not in SCRATCH_CATEGORIES or not text:
            category, text = "motion", raw.strip()
        blocks.append(
            f'<div class="sb sb-{category}" style="--depth:{depth}" data-depth="{depth}" '
            f'data-src="{html.escape(text.strip())}">{inline(text)}</div>'
        )
    return (
        '<div class="scratch-runner" data-scratch>'
        '<div class="scratch-bar"><span class="runner-lang">🧩 Scratch</span><span class="runner-buttons">'
        f'<button type="button" class="btn btn-flag" data-scratch-run>{FLAG_SVG} {_("scratch_run")}</button>'
        f'<button type="button" class="btn btn-stop" data-scratch-stop hidden title="{_("scratch_stop")}">⏹ {_("scratch_stop")}</button>'
        "</span></div>"
        f'<div class="scratch-stack">{"".join(blocks)}</div>'
        f'<div class="scratch-stage-wrap" data-stage-wrap hidden aria-label="{_("stage")}"></div>'
        "</div>"
    )


def mermaid_html(code):
    # Mermaid matnni textContent orqali ōqiydi, şuning uçun ekranlaş xavfsiz va tōḡri
    return f'<figure class="mermaid-wrap"><pre class="mermaid">{html.escape(code.strip())}</pre></figure>'


def fence_body(language, code):
    if language == "python-run":
        return runner_html(code)
    if language == "scratch":
        return scratch_html(code)
    if language == "mermaid":
        return mermaid_html(code)
    if is_runnable_cpp(language, code):
        return cpp_runner_html(code)
    if is_runnable_js(language, code):
        return js_runner_html(code)
    return code_html(language, code)


def is_runnable_cpp(language, code):
    """Faqat tōliq dastur (main() bor) işga tuşiriladi; qisqa parçalar oddiy kod bōlib qoladi."""
    return language in {"cpp", "c++"} and re.search(r"\bmain\s*\(", code) is not None


def tabs_html(body, group_id):
    fences = FENCE_RE.findall(body)
    if not fences:
        return ""
    buttons, panels = [], []
    for index, (language, code) in enumerate(fences):
        label, icon = TAB_LABELS.get(language, (language or "Code", "📄"))
        if language == "text":
            label = _("output")
        selected = "true" if index == 0 else "false"
        tab_id = f"{group_id}-{index}"
        buttons.append(
            f'<button type="button" role="tab" class="tab" id="tab-{tab_id}" '
            f'aria-controls="panel-{tab_id}" aria-selected="{selected}" '
            f'data-lang="{html.escape(language)}">{icon} {html.escape(label)}</button>'
        )
        hidden = "" if index == 0 else " hidden"
        panels.append(
            f'<div class="tab-panel" role="tabpanel" id="panel-{tab_id}" '
            f'aria-labelledby="tab-{tab_id}"{hidden}>{fence_body(language, code)}</div>'
        )
    return (
        f'<div class="code-tabs" data-tabs><div class="tab-list" role="tablist">{"".join(buttons)}</div>'
        f'{"".join(panels)}</div>'
    )


def parse_quiz(body):
    """:::quiz blokidagi savollar: [{"text", "options", "answer", "explain"}] (faqat tōḡri tuzilganlari)."""
    questions = []
    current = None
    for raw in body.splitlines():
        line = raw.strip()
        if not line:
            continue
        marker, text = line[0], line[1:].strip()
        if marker == "?":
            current = {"text": text, "options": [], "answer": None, "explain": ""}
            questions.append(current)
        elif current is None:
            continue
        elif marker in "+-":
            if marker == "+":
                current["answer"] = len(current["options"])
            current["options"].append(text)
        elif marker == ">":
            current["explain"] = (current["explain"] + " " + text).strip()
    return [question for question in questions if question["answer"] is not None and len(question["options"]) >= 2]


def quiz_html(body):
    parts = []
    for number, question in enumerate(parse_quiz(body), start=1):
        options = "".join(
            f'<button type="button" class="quiz-opt" data-i="{i}">'
            f'<span class="quiz-letter">{"ABCDEF"[i]}</span><span>{inline(option)}</span></button>'
            for i, option in enumerate(question["options"])
        )
        explain = (
            f'<p class="quiz-explain" hidden>{inline(question["explain"])}</p>' if question["explain"] else ""
        )
        parts.append(
            f'<div class="quiz-q" data-answer="{question["answer"]}">'
            f'<p class="quiz-text"><span class="quiz-num">{number}</span><span class="quiz-q-text">{inline(question["text"])}</span></p>'
            f'<div class="quiz-options">{options}</div>'
            f'<p class="quiz-feedback" aria-live="polite"></p>{explain}</div>'
        )
    if not parts:
        return ""
    return (
        '<section class="quiz" data-quiz><div class="quiz-head"><span aria-hidden="true">✦</span>'
        f' {_("quiz")} <span class="quiz-score" data-quiz-score></span></div>{"".join(parts)}</section>'
    )


def note_html(kind, title, body):
    inner = markdown.markdown(body, extensions=["fenced_code", "tables"])
    heading = html.escape(title.strip()) or _(kind)
    return (
        f'<aside class="callout callout-{kind}"><div class="callout-title">'
        f'<span aria-hidden="true">{NOTE_ICONS.get(kind, "💡")}</span> {heading}</div>{inner}</aside>'
    )


def widget_html(name):
    return (
        f'<div class="widget" data-widget="{html.escape(name)}">'
        f'<p class="widget-loading">{_("loading")}</p></div>'
    )


def render_markdown(source, number=None, lang="uz"):
    """Markdown → (html, toc). toc: [{"id", "title", "number", "children": [...]}]."""
    global _lang
    _lang = lang if lang in TEXT else "uz"
    stash = []

    def keep(fragment):
        stash.append(fragment)
        return f"\n\nYDBLOCK{len(stash) - 1:04d}\n\n"

    def replace_block(match):
        kind, args, body = match.group(1), match.group(2), match.group(3)
        if kind == "tabs":
            return keep(tabs_html(body, f"t{len(stash)}"))
        if kind == "quiz":
            return keep(quiz_html(body))
        if kind in NOTE_ICONS:
            return keep(note_html(kind, args, body))
        return match.group(0)

    source = source.replace("\r\n", "\n")
    source = WIDGET_RE.sub(lambda m: keep(widget_html(m.group(1))), source)
    source = BLOCK_RE.sub(replace_block, source)

    def replace_fence(match):
        language, code = match.group(1), match.group(2)
        if language in {"python-run", "scratch", "mermaid"} or is_runnable_cpp(language, code) or is_runnable_js(language, code):
            return keep(fence_body(language, code))
        return keep(code_html(language, code))

    source = FENCE_RE.sub(replace_fence, source)

    md = markdown.Markdown(
        extensions=["tables", "toc", "sane_lists"],
        extension_configs={"toc": {"toc_depth": "2-3"}},
    )
    body = md.convert(source)
    body = PLACEHOLDER_RE.sub(lambda m: stash[int((m.group(1) or m.group(2))[7:])], body)
    body = body.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")

    toc = []
    for h2_index, token in enumerate(md.toc_tokens, start=1):
        h2_number = f"{number}.{h2_index}" if number else None
        body = _number_heading(body, 2, token["id"], h2_number)
        children = []
        for h3_index, child in enumerate(token.get("children", []), start=1):
            h3_number = f"{h2_number}.{h3_index}" if h2_number else None
            body = _number_heading(body, 3, child["id"], h3_number)
            children.append({"id": child["id"], "title": html.unescape(child["name"]), "number": h3_number})
        toc.append({"id": token["id"], "title": html.unescape(token["name"]), "number": h2_number, "children": children})
    return body, toc


def _number_heading(body, level, anchor, number):
    pattern = re.compile(rf'(<h{level} id="{re.escape(anchor)}">)(.*?)(</h{level}>)', re.S)
    prefix = f'<span class="sec-num">{number}</span>' if number else ""
    link = f'<a class="anchor" href="#{anchor}" aria-label="{_("anchor")}">#</a>'
    return pattern.sub(lambda m: f"{m.group(1)}{prefix}{m.group(2)}{link}{m.group(3)}", body, count=1)


def plain_text(source):
    """Qidiruv uçun Markdown'dan oddiy matn."""
    text = WIDGET_RE.sub(" ", source)
    text = re.sub(r"^:::\w*.*$", " ", text, flags=re.M)
    text = re.sub(r"^```.*$", " ", text, flags=re.M)
    text = re.sub(r"^[?+\->]\s", " ", text, flags=re.M)
    text = re.sub(r"[#*`|>\[\]()_]", " ", text)
    return re.sub(r"\s+", " ", text).strip()
