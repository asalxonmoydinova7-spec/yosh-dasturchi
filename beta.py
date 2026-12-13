"""Sinov (beta) rejimi: yuqoridagi “Sinov rejimi” çizigi, sōrovnoma va foydalanuvçilar qayerdan kelganini sanaş.

Manba (qayerdan kelgan):
    Har bir joy uçun alohida havola tarqatiladi: https://sayt/uz/?from=maktab5, ?from=telegram …
    (utm_source ham qabul qilinadi). Birinçi kelganda source_visits jadvalida şu kun uçun hisob +1
    (bir sessiyada bir marta), manba sessiyada eslab qolinadi va foydalanuvçi birinçi marta kirganda
    users.source ga yoziladi. Faqat qisqa yorliq saqlanadi: [a-z0-9_.-], 40 belgigaça.

Sōrovnoma: /<til>/sorovnoma/ — 4 ta qisqa savol va ixtiyoriy izoh (survey_responses jadvali).
Kirgan foydalanuvçining yangi javobi avvalgisini almaştiradi (bir kişi — bir javob).

Çiziq BETA_MODE=0 bilan ōçiriladi (Render → Environment).
"""

import re
from datetime import datetime, timezone

from flask import g, redirect, render_template, request, session, url_for

import community
import config
import security

SOURCE_RE = re.compile(r"^[a-z0-9][a-z0-9_.-]{0,39}$")

ROLES = ("pupil", "student", "teacher", "parent", "other")
FAVORITES = ("lessons", "games", "exam", "materials", "other")
RECOMMEND = ("yes", "maybe", "no")
CLARITY = (1, 2, 3, 4, 5)
MISSING_MAX = 2000


# ---------------------------------------------------------------- manbalar
def clean_source(value):
    value = str(value or "").strip().lower()[:40]
    return value if SOURCE_RE.match(value) else ""


def capture_source():
    """?from=… (yoki utm_source) bilan kelgan taşrifni sanaydi. Kiriş oynasidan oldin işlaydi."""
    if request.method != "GET" or request.blueprint == "admin" or request.path.startswith(("/static/", "/api/")):
        return None
    source = clean_source(request.args.get("from") or request.args.get("utm_source"))
    if not source or session.get("src_seen") == source:
        return None
    session["src_seen"] = source
    session["src"] = source  # oxirgi kelgan manba — yangi akkaunt şunga yoziladi
    db = community.get_db()
    db.execute(
        "INSERT INTO source_visits (source, day, count) VALUES (?, ?, 1) "
        "ON CONFLICT(source, day) DO UPDATE SET count = source_visits.count + 1",
        (source, datetime.now(timezone.utc).strftime("%Y-%m-%d")),
    )
    db.commit()
    return None


def session_source():
    return clean_source(session.get("src"))


# ---------------------------------------------------------------- sōrovnoma
def _choice(form, name, allowed):
    value = form.get(name, "")
    if isinstance(allowed[0], int):
        try:
            value = int(value)
        except (TypeError, ValueError):
            return None
    return value if value in allowed else None


def survey_page():
    import auth

    user = auth.current_user()
    errors, values = [], {}
    if request.method == "POST":
        form = request.form
        if form.get("website"):  # bot tōldiradigan yaşirin maydon
            return redirect(url_for("survey_page", sent=1))
        values = {
            "role": _choice(form, "role", ROLES),
            "clarity": _choice(form, "clarity", CLARITY),
            "favorite": _choice(form, "favorite", FAVORITES),
            "recommend": _choice(form, "recommend", RECOMMEND),
            "missing": security.clean_text(form.get("missing"), MISSING_MAX),
        }
        errors = [key for key in ("role", "clarity", "favorite", "recommend") if values[key] is None]
        if not errors:
            if community.throttled("survey"):
                errors = ["too_fast"]
            else:
                save_response(user, values)
                return redirect(url_for("survey_page", sent=1))
    answered = False
    if user is not None:
        answered = community.get_db().execute(
            "SELECT 1 FROM survey_responses WHERE user_id = ?", (user["id"],)
        ).fetchone() is not None
    return render_template(
        "survey.html", roles=ROLES, favorites=FAVORITES, recommend=RECOMMEND, clarity=CLARITY,
        errors=errors, values=values, sent=request.args.get("sent") == "1", answered=answered,
        missing_max=MISSING_MAX,
    ), (400 if errors else 200)


def save_response(user, values):
    db = community.get_db()
    user_id = int(user["id"]) if user is not None else None
    if user_id is not None:
        db.execute("DELETE FROM survey_responses WHERE user_id = ?", (user_id,))
    db.execute(
        "INSERT INTO survey_responses (user_id, role, clarity, favorite, recommend, missing, lang, source, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (user_id, values["role"], values["clarity"], values["favorite"], values["recommend"], values["missing"],
         g.get("lang") or "uz", session_source(), community.now_iso()),
    )
    db.commit()
    name = user["full_name"] if user is not None else "mehmon"
    text = (f"📋 Yangi sōrovnoma javobi: {community.esc(name)}\n"
            f"Tuşunarlilik: {values['clarity']}/5 · Rol: {values['role']} · Yoqqan: {values['favorite']} · "
            f"Tavsiya: {values['recommend']}")
    if values["missing"]:
        text += f"\n\n{community.esc(values['missing'][:500])}"
    community.send_telegram(text)


def init_app(app):
    app.config.setdefault("BETA_MODE", config.BETA_MODE)
    # Kiriş oynasidan (auth.require_login) OLDIN ulanadi — ?from=… havolasi kirişsiz ham sanalsin
    app.before_request(capture_source)
    app.add_url_rule("/<lang>/sorovnoma/", "survey_page", survey_page, methods=["GET", "POST"])

    @app.context_processor
    def _beta_globals():
        return {"beta_mode": bool(app.config.get("BETA_MODE"))}
