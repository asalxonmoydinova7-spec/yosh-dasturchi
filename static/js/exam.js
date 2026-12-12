/* Yakuniy imtihon: savollar, taymer, amaliy topşiriqlarni brauzerda (Pyodide) bajariş va natija.
   Tōḡri javoblar va kutilgan natijalar brauzerga kelmaydi — javoblar serverda (exam.py) tekşiriladi. */
(() => {
  "use strict";

  const root = document.querySelector("[data-exam]");
  if (!root) return;

  const T = window.YD_EXAM || {};
  const fmt = (key, values = {}) => (T[key] || key).replace(/\{(\w+)\}/g, (_, name) => (name in values ? values[name] : `{${name}}`));
  const $ = (selector, scope = root) => scope.querySelector(selector);
  const LEVEL = root.dataset.level;
  const LANG = root.dataset.lang;
  const STORE = `yd-exam:${LEVEL}`;
  const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js";

  const intro = $("[data-exam-intro]");
  const run = $("[data-exam-run]");
  const result = $("[data-exam-result]");
  const questionBox = $("[data-exam-question]");
  const dots = $("[data-exam-dots]");
  const timer = $("[data-exam-timer]");
  const progress = $("[data-exam-progress]");
  const status = $("[data-exam-status]");
  const prevButton = $("[data-exam-prev]");
  const nextButton = $("[data-exam-next]");
  const finishButton = $("[data-exam-finish]");
  const confirmBox = $("[data-exam-confirm]");

  let state = null;      // {attempt, questions, answers, current, endsAt}
  let tick = null;
  let submitting = false;
  let armed = false;     // true — imtihon ketmoqda: çiqiş/skrinşot imtihonni tōxtatadi

  // ---------------------------------------------------------------- saqlaş (sahifa yangilansa ham davom etadi)
  function save() {
    if (!state) return;
    try {
      sessionStorage.setItem(STORE, JSON.stringify({ attempt: state.attempt, answers: state.answers, current: state.current }));
    } catch { /* xotira yopiq bōlsa ham imtihon davom etadi */ }
  }
  function forget() {
    try { sessionStorage.removeItem(STORE); } catch { /* — */ }
  }
  function saved() {
    try { return JSON.parse(sessionStorage.getItem(STORE)); } catch { return null; }
  }

  // CSRF token (base.html → window.YD.csrf): har bir POST sōrovda serverga qaytariladi
  const csrf = () => (window.YD && typeof window.YD.csrf === "function" ? window.YD.csrf() : "");

  async function api(url, body) {
    const options = body === undefined ? {} : {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf() },
      body: JSON.stringify(body),
    };
    const response = await fetch(url, options);
    let data = {};
    try { data = await response.json(); } catch { /* — */ }
    return { status: response.status, data };
  }

  // ---------------------------------------------------------------- boşlaş
  const startForm = $("[data-exam-start]");
  const startStatus = $("[data-start-status]");
  startForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const name = startForm.elements.name.value.trim();
    if (name.length < 3) {
      startStatus.className = "form-status error";
      startStatus.textContent = T.exam_err_name;
      startForm.elements.name.focus();
      return;
    }
    const button = startForm.querySelector("button[type=submit]");
    button.disabled = true;
    startStatus.className = "form-status";
    startStatus.textContent = T.exam_sending;
    try {
      const { status: code, data } = await api("/api/exam/start", {
        level: LEVEL, lang: LANG, name, website: startForm.elements.website.value,
      });
      if (!data.ok) {
        startStatus.className = "form-status error";
        startStatus.textContent = data.error === "bad_name" ? T.exam_err_name : code === 429 ? T.exam_too_many : T.err_generic;
        return;
      }
      begin(data, null);
    } catch {
      startStatus.className = "form-status error";
      startStatus.textContent = T.err_generic;
    } finally {
      button.disabled = false;
    }
  });

  function begin(data, previous) {
    const answers = previous && Array.isArray(previous.answers) && previous.answers.length === data.questions.length
      ? previous.answers : data.questions.map(() => null);
    state = {
      attempt: data.attempt,
      questions: data.questions,
      answers,
      current: previous && Number.isInteger(previous.current) ? Math.min(previous.current, data.questions.length - 1) : 0,
      endsAt: Date.now() + data.remaining * 1000,
    };
    save();
    intro.hidden = true;
    result.hidden = true;
    run.hidden = false;
    confirmBox.hidden = true;
    document.documentElement.classList.add("exam-active");
    armed = true;
    buildDots();
    show(state.current);
    clearInterval(tick);
    tick = setInterval(updateTimer, 500);
    updateTimer();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // Tugallanmagan uriniş bōlsa — davom ettiramiz
  const previous = saved();
  if (previous && previous.attempt && previous.aborted) {
    sendAbort(previous.attempt, previous.aborted).then(forget);
    showAborted(previous.aborted);
  } else if (previous && previous.attempt) {
    api(`/api/exam/${encodeURIComponent(previous.attempt)}?lang=${LANG}`).then(({ data }) => {
      forget();
      if (data.ok) begin(data, previous);
      else if (data.error === "aborted") showAborted(data.reason);
    }).catch(() => {});
  }

  // ---------------------------------------------------------------- taymer
  function updateTimer() {
    const left = Math.max(0, Math.round((state.endsAt - Date.now()) / 1000));
    const minutes = Math.floor(left / 60);
    const seconds = String(left % 60).padStart(2, "0");
    timer.textContent = `⏱ ${minutes}:${seconds}`;
    timer.classList.toggle("warn", left <= 120);
    timer.classList.toggle("danger", left <= 30);
    if (left <= 0) {
      clearInterval(tick);
      finish(true);
    }
  }

  // ---------------------------------------------------------------- savollar
  function answered(index) {
    const question = state.questions[index];
    const answer = state.answers[index];
    if (question.type === "code") return !!(answer && answer.code && answer.code.trim() !== question.starter.trim());
    return answer !== null && answer !== undefined;
  }

  function buildDots() {
    dots.textContent = "";
    state.questions.forEach((question, index) => {
      const dot = document.createElement("button");
      dot.type = "button";
      dot.className = `exam-dot type-${question.type}`;
      dot.textContent = index + 1;
      dot.setAttribute("aria-label", fmt("exam_q_of", { n: index + 1, total: state.questions.length }));
      dot.addEventListener("click", () => show(index));
      dots.append(dot);
    });
    refreshDots();
  }

  function refreshDots() {
    [...dots.children].forEach((dot, index) => {
      dot.classList.toggle("done", answered(index));
      dot.classList.toggle("current", index === state.current);
      if (index === state.current) dot.setAttribute("aria-current", "step"); else dot.removeAttribute("aria-current");
    });
    const done = state.questions.filter((_, index) => answered(index)).length;
    progress.textContent = `✓ ${done} / ${state.questions.length}`;
  }

  function el(tag, className, html) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (html !== undefined) node.innerHTML = html;   // faqat serverda ekranlangan HTML
    return node;
  }

  function codeBlock(text, language) {
    const pre = el("pre", `exam-code lang-${language}`);
    const code = document.createElement("code");
    code.textContent = text;
    pre.append(code);
    return pre;
  }

  function show(index) {
    state.current = index;
    save();
    const question = state.questions[index];
    questionBox.textContent = "";
    const head = el("div", "exam-q-head");
    head.append(
      el("span", "exam-q-num", fmt("exam_q_of", { n: index + 1, total: state.questions.length })),
      el("span", `exam-q-type type-${question.type}`, `${T[`exam_type_${question.type}`]} · ${fmt("exam_points", { n: question.points })}`),
    );
    questionBox.append(head);

    if (question.type === "choice" || question.type === "output") renderOptions(question, index);
    else if (question.type === "bugline") renderBugline(question, index);
    else renderCode(question, index);

    prevButton.disabled = index === 0;
    nextButton.hidden = index === state.questions.length - 1;
    refreshDots();
    status.textContent = "";
  }

  function renderOptions(question, index) {
    questionBox.append(el("p", "exam-q-text", question.text));
    if (question.code !== undefined) questionBox.append(codeBlock(question.code, question.code_lang));
    const list = el("div", `exam-options${question.mono ? " mono" : ""}`);
    list.setAttribute("role", "radiogroup");
    question.options.forEach((option, optionIndex) => {
      const button = el("button", "exam-option");
      button.type = "button";
      button.setAttribute("role", "radio");
      button.setAttribute("aria-checked", String(state.answers[index] === optionIndex));
      button.append(el("span", "exam-letter", "ABCDEF"[optionIndex]), el("span", "exam-option-text", option));
      button.addEventListener("click", () => {
        state.answers[index] = optionIndex;
        list.querySelectorAll(".exam-option").forEach((other, otherIndex) => other.setAttribute("aria-checked", String(otherIndex === optionIndex)));
        save();
        refreshDots();
      });
      list.append(button);
    });
    questionBox.append(list);
  }

  function renderBugline(question, index) {
    questionBox.append(el("p", "exam-q-text", question.text));
    const goal = el("p", "exam-goal");
    goal.append(el("strong", "", `🎯 ${T.exam_goal}: `), el("span", "", question.goal));
    questionBox.append(goal);
    const lines = el("ol", `exam-lines lang-${question.code_lang}`);
    question.lines.forEach((text, lineIndex) => {
      const number = lineIndex + 1;
      const item = el("li");
      const button = el("button", "exam-line");
      button.type = "button";
      button.setAttribute("aria-pressed", String(state.answers[index] === number));
      button.setAttribute("aria-label", fmt("exam_line", { n: number }));
      const num = el("span", "exam-line-num");
      num.textContent = number;
      const code = el("code", "exam-line-code");
      code.textContent = text || " ";
      button.append(num, code);
      button.addEventListener("click", () => {
        state.answers[index] = number;
        lines.querySelectorAll(".exam-line").forEach((other, otherIndex) => other.setAttribute("aria-pressed", String(otherIndex + 1 === number)));
        save();
        refreshDots();
      });
      item.append(button);
      lines.append(item);
    });
    questionBox.append(lines);
  }

  function renderCode(question, index) {
    questionBox.append(el("h2", "exam-task-title", `⌨️ ${question.title}`), el("div", "exam-task", question.task));
    const answer = state.answers[index] || { code: question.starter };
    state.answers[index] = answer;
    const editor = el("textarea", "exam-editor");
    editor.spellcheck = false;
    editor.setAttribute("autocapitalize", "off");
    editor.setAttribute("aria-label", question.title);
    editor.value = answer.code;
    const fit = () => { editor.style.height = "auto"; editor.style.height = `${Math.max(160, editor.scrollHeight + 4)}px`; };
    editor.addEventListener("input", () => { answer.code = editor.value; answer.outputs = null; save(); refreshDots(); fit(); });
    editor.addEventListener("keydown", (event) => {
      if (event.key === "Tab" && !event.shiftKey) {
        event.preventDefault();
        const { selectionStart: start, selectionEnd: end, value } = editor;
        editor.value = `${value.slice(0, start)}    ${value.slice(end)}`;
        editor.selectionStart = editor.selectionEnd = start + 4;
        editor.dispatchEvent(new Event("input"));
      }
    });
    const bar = el("div", "exam-code-bar");
    const runButton = el("button", "btn btn-run", T.exam_run);
    runButton.type = "button";
    const resetButton = el("button", "btn btn-ghost btn-sm", "↺");
    resetButton.type = "button";
    resetButton.title = T.exam_reset_code;
    resetButton.setAttribute("aria-label", T.exam_reset_code);
    bar.append(runButton, resetButton);
    const output = el("div", "exam-run-output");
    output.hidden = true;
    output.setAttribute("aria-live", "polite");
    resetButton.addEventListener("click", () => { editor.value = question.starter; editor.dispatchEvent(new Event("input")); });
    runButton.addEventListener("click", async () => {
      runButton.disabled = true;
      output.hidden = false;
      output.textContent = T.exam_py_running;
      try {
        await loadPython(output);
        output.textContent = "";
        for (const input of question.inputs) {
          const { out, err } = await execute(editor.value, input);
          const block = el("div", "exam-run-case");
          block.append(labelled(T.exam_input_used, input), labelled(T.exam_output, out || (err ? "" : T.exam_py_silent), err));
          output.append(block);
        }
      } catch {
        output.textContent = T.exam_py_failed;
      } finally {
        runButton.disabled = false;
      }
    });
    questionBox.append(editor, bar, output);
    requestAnimationFrame(fit);
  }

  function labelled(label, text, error) {
    const wrap = el("div", "exam-run-part");
    wrap.append(el("span", "exam-run-label", label));
    const pre = document.createElement("pre");
    pre.textContent = text;
    if (error) {
      const span = el("span", "err");
      span.textContent = `${text ? "\n" : ""}${error}`;
      pre.append(span);
    }
    wrap.append(pre);
    return wrap;
  }

  prevButton.addEventListener("click", () => state.current > 0 && show(state.current - 1));
  nextButton.addEventListener("click", () => state.current < state.questions.length - 1 && show(state.current + 1));
  // Tasdiqlaş sahifa içida: brauzerning confirm() oynasi fokusni olib, imtihonni tōxtatib yuborişi mumkin
  finishButton.addEventListener("click", () => {
    const missing = state.questions.filter((_, index) => !answered(index)).length;
    $("[data-exam-confirm-text]").textContent = fmt("exam_confirm_finish", { n: missing });
    confirmBox.hidden = false;
    $("[data-exam-confirm-yes]").focus();
  });
  $("[data-exam-confirm-no]").addEventListener("click", () => { confirmBox.hidden = true; });
  $("[data-exam-confirm-yes]").addEventListener("click", () => { confirmBox.hidden = true; finish(false); });

  // ---------------------------------------------------------------- qat’iy rejim: çiqiş va skrinşotni aniqlaş
  function violation(reason) {
    if (!armed || submitting || !state) return;
    armed = false;
    clearInterval(tick);
    const attempt = state.attempt;
    state = null;
    // Belgi saqlanadi: sahifa yangilansa ham imtihon davom ettirilmaydi, tōxtatiş sōrovi qayta yuboriladi
    try { sessionStorage.setItem(STORE, JSON.stringify({ attempt, aborted: reason })); } catch { /* — */ }
    sendAbort(attempt, reason);
    showAborted(reason);
  }

  function sendAbort(attempt, reason) {
    // keepalive: sahifa yopilayotgan bōlsa ham sōrov serverga yetib boradi
    try {
      return fetch(`/api/exam/${encodeURIComponent(attempt)}/abort`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf() },
        body: JSON.stringify({ reason }),
        keepalive: true,
      }).catch(() => {});
    } catch {
      return Promise.resolve();
    }
  }

  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") violation("hidden");
  });
  window.addEventListener("blur", (event) => {
    if (event.target === window) violation("blur");
  });
  window.addEventListener("pagehide", () => violation("leave"));
  window.addEventListener("beforeprint", () => violation("print"));
  const screenshotKey = (event) => {
    const key = event.key || "";
    const code = event.code || "";
    if (key === "PrintScreen" || code === "PrintScreen" || event.keyCode === 44) return "screenshot";
    // macOS: Cmd+Shift+3/4/5 (tizim ōzi ushlab qolmasa), Windows: Win+Shift+S (oyna fokusni yōqotadi — “blur”)
    if (event.metaKey && event.shiftKey && /^(Digit[345]|KeyS)$/.test(code)) return "screenshot";
    if ((event.ctrlKey || event.metaKey) && (key.toLowerCase() === "p" || code === "KeyP")) return "print";
    return null;
  };
  ["keydown", "keyup"].forEach((type) => {
    window.addEventListener(type, (event) => {
      const reason = armed && screenshotKey(event);
      if (reason) {
        event.preventDefault();
        violation(reason);
      }
    }, true);
  });
  // Nusxalaş taqiqlangan: imtihon davomida matnni nusxalab, kesib, joylab, belgilab yoki sudrab bōlmaydi.
  // Kod muharririga faqat qōlda yoziladi (joylaş ham taqiqlangan — tayyor kodni olib kelib bōlmasin).
  const toast = $("[data-exam-toast]");
  let toastTimer = null;
  function blocked(event) {
    event.preventDefault();
    event.stopPropagation();
    toast.textContent = T.exam_copy_blocked;
    toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { toast.hidden = true; }, 2200);
  }
  const inEditor = (target) => !!(target && target.closest && target.closest(".exam-editor"));
  ["copy", "cut", "paste", "contextmenu", "dragstart", "drop"].forEach((type) => {
    document.addEventListener(type, (event) => { if (armed) blocked(event); }, true);
  });
  document.addEventListener("selectstart", (event) => {
    if (armed && !inEditor(event.target)) event.preventDefault();
  }, true);
  window.addEventListener("keydown", (event) => {
    if (!armed || !(event.ctrlKey || event.metaKey) || event.altKey) return;
    const key = (event.key || "").toLowerCase();
    const code = event.code || "";
    const hit = (letter) => key === letter || code === `Key${letter.toUpperCase()}`;
    // C/X/V — nusxalaş, kesiş, joylaş; S — sahifani saqlaş; U — manba kodi; A — muharrirdan taşqarida hammasini belgilaş
    if (hit("c") || hit("x") || hit("v") || hit("s") || hit("u") || (hit("a") && !inEditor(event.target))
        || (event.shiftKey && (hit("i") || hit("j") || hit("c")))) {
      blocked(event);
    }
  }, true);
  // Ōtgan (bloklanmagan) belgilaşni ham olib taşlaymiz
  document.addEventListener("selectionchange", () => {
    if (!armed || inEditor(document.activeElement)) return;
    const selection = window.getSelection();
    if (selection && !selection.isCollapsed) selection.removeAllRanges();
  });

  function showAborted(reason) {
    document.documentElement.classList.remove("exam-active");
    run.hidden = true;
    intro.hidden = true;
    result.hidden = false;
    result.textContent = "";
    const box = el("div", "exam-result-card aborted");
    const title = el("h2");
    title.textContent = `⛔ ${T.exam_aborted_title}`;
    const why = el("p", "lead");
    why.textContent = T[`exam_aborted_${reason}`] || T.exam_aborted_leave;
    const note = el("p", "muted");
    note.textContent = T.exam_aborted_note;
    box.append(title, why, note, retryButtons());
    result.append(box);
    window.scrollTo({ top: 0 });
  }

  // ---------------------------------------------------------------- Python (Pyodide)
  const RUNNER = `
import builtins, io, sys, time, traceback

def _yd_exam_run(code, data):
    lines = data.split("\\n")
    position = [0]

    def fake_input(prompt=""):
        if position[0] >= len(lines):
            raise EOFError("input() — no more data")
        value = lines[position[0]]
        position[0] += 1
        return value

    out = io.StringIO()
    old_out, old_input = sys.stdout, builtins.input
    sys.stdout, builtins.input = out, fake_input
    started, counter = time.time(), [0]

    def tracer(frame, event, arg):
        counter[0] += 1
        if counter[0] % 2000 == 0 and time.time() - started > 3:
            raise TimeoutError("timeout")
        return tracer

    error = ""
    sys.settrace(tracer)
    try:
        exec(compile(code, "<exam>", "exec"), {"__name__": "__main__", "input": fake_input})
    except SystemExit:
        pass
    except BaseException as exc:
        if isinstance(exc, TimeoutError) and str(exc) == "timeout":
            error = "TIMEOUT"
        else:
            line = getattr(exc, "lineno", None) if isinstance(exc, SyntaxError) else None
            for frame in traceback.extract_tb(exc.__traceback__):
                if frame.filename == "<exam>":
                    line = frame.lineno
            message = traceback.format_exception_only(type(exc), exc)[-1].strip()
            error = (f"[{line}] " if line else "") + message
    finally:
        sys.settrace(None)
        sys.stdout, builtins.input = old_out, old_input
    return out.getvalue(), error
`;
  let pyodidePromise = null;
  function loadPython(output) {
    if (pyodidePromise) return pyodidePromise;
    if (output) output.textContent = T.exam_py_loading;
    pyodidePromise = new Promise((resolve, reject) => {
      const start = () => window.loadPyodide().then(async (py) => {
        await py.runPythonAsync(RUNNER);
        resolve(py);
      }, reject);
      if (window.loadPyodide) { start(); return; }
      const script = document.createElement("script");
      script.src = PYODIDE_URL;
      script.onload = start;
      script.onerror = () => reject(new Error("load"));
      document.head.append(script);
    }).catch((error) => {
      pyodidePromise = null;
      throw error;
    });
    return pyodidePromise;
  }

  async function execute(code, input) {
    const py = await loadPython();
    await new Promise((resolve) => setTimeout(resolve, 10));   // “Bajarilmoqda…” matni çizilib ulgursin
    const fn = py.globals.get("_yd_exam_run");
    const proxy = fn(code, input);
    const [out, error] = proxy.toJs();
    proxy.destroy();
    fn.destroy();
    return { out, err: error === "TIMEOUT" ? T.exam_py_timeout : error };
  }

  // ---------------------------------------------------------------- yakunlaş
  async function collectAnswers() {
    const answers = [];
    for (let index = 0; index < state.questions.length; index += 1) {
      const question = state.questions[index];
      const answer = state.answers[index];
      if (question.type !== "code") {
        answers.push(Number.isInteger(answer) ? answer : null);
        continue;
      }
      if (!answered(index)) { answers.push(null); continue; }
      const outputs = [];
      for (const input of question.inputs) {
        const { out } = await execute(answer.code, input);
        outputs.push(out);
      }
      answers.push(outputs);
    }
    return answers;
  }

  async function finish(automatic) {
    if (submitting || !state) return;
    submitting = true;
    armed = false;
    clearInterval(tick);
    [prevButton, nextButton, finishButton].forEach((button) => { button.disabled = true; });
    status.className = "form-status";
    let answers;
    try {
      if (state.questions.some((question, index) => question.type === "code" && answered(index))) {
        status.textContent = T.exam_checking;
        try {
          await loadPython();
        } catch {
          status.textContent = T.exam_py_failed;
        }
      }
      answers = await collectAnswers().catch(() => state.answers.map((answer) => (Number.isInteger(answer) ? answer : null)));
      status.textContent = T.exam_sending;
      const { data } = await api(`/api/exam/${encodeURIComponent(state.attempt)}/submit`, { answers, lang: LANG });
      if (!data.ok) {
        forget();
        showMessage(data.error === "expired" ? T.exam_expired : data.error === "finished" ? T.exam_finished_already : T.err_generic);
        return;
      }
      forget();
      showResult(data);
    } catch {
      // Tarmoq xatosi: javoblar saqlanib qoladi, yana bosib yuboriş mumkin
      status.className = "form-status error";
      status.textContent = T.err_generic;
      [prevButton, nextButton, finishButton].forEach((button) => { button.disabled = false; });
      submitting = false;
      armed = true;
      if (!automatic) tick = setInterval(updateTimer, 500);
    }
  }

  function showMessage(text) {
    document.documentElement.classList.remove("exam-active");
    run.hidden = true;
    result.hidden = false;
    result.textContent = "";
    const box = el("div", "exam-result-card fail");
    const p = el("p", "lead");
    p.textContent = text;
    box.append(p, retryButtons());
    result.append(box);
  }

  function retryButtons() {
    const actions = el("div", "exam-result-actions");
    const retry = el("button", "btn btn-primary", `↻ ${T.exam_retry}`);
    retry.type = "button";
    retry.addEventListener("click", () => { forget(); window.location.reload(); });
    const hub = el("a", "btn btn-ghost", "🏅");
    hub.href = root.dataset.hub;
    actions.append(retry, hub);
    return actions;
  }

  function showResult(data) {
    document.documentElement.classList.remove("exam-active");
    run.hidden = true;
    result.hidden = false;
    result.textContent = "";
    const card = el("div", `exam-result-card ${data.passed ? "pass" : "fail"}`);
    const ring = el("div", "exam-ring");
    ring.style.setProperty("--p", data.percent);
    ring.append(el("span", "", `${data.percent}%`));
    const head = el("div", "exam-result-head");
    const title = el("h2");
    title.textContent = data.passed ? T.exam_result_pass : T.exam_result_fail;
    const score = el("p", "exam-result-score");
    score.textContent = fmt("exam_score", { points: data.points, max: data.max_points, percent: data.percent });
    head.append(title, score);
    if (!data.passed) {
      const need = el("p", "muted");
      need.textContent = fmt("exam_need", { p: data.pass_percent });
      head.append(need);
    }
    card.append(ring, head);
    result.append(card);

    if (data.certificate) {
      const cert = data.certificate;
      const section = el("section", "exam-cert");
      const h = el("h2");
      h.textContent = `🏅 ${T.exam_cert_title}`;
      const figure = el("figure", "cert-figure");
      figure.dataset.cert = "";
      figure.dataset.certImage = cert.image;
      figure.dataset.certId = cert.id;
      const img = document.createElement("img");
      img.src = cert.image;
      img.alt = `${cert.id} — ${cert.name}`;
      img.width = 1123;
      img.height = 794;
      figure.append(img);
      const actions = el("div", "cert-actions");
      const png = el("button", "btn btn-primary", T.exam_download_png);
      png.type = "button";
      png.dataset.certDownload = "png";
      const pdf = el("button", "btn btn-soft", T.exam_download_pdf);
      pdf.type = "button";
      pdf.dataset.certDownload = "pdf";
      const link = el("a", "btn btn-ghost", `🔗 ${T.exam_cert_open}`);
      link.href = cert.page;
      actions.append(png, pdf, link);
      section.append(h, figure, actions);
      result.append(section);
      if (window.YDCert) window.YDCert.bind(section);
    }

    const review = el("section", "exam-review");
    const reviewTitle = el("h2");
    reviewTitle.textContent = `📚 ${T.exam_review_title}`;
    review.append(reviewTitle);
    if (data.topics.length) {
      const list = el("ul", "exam-topics");
      data.topics.forEach((topic) => {
        const item = el("li");
        const link = el("a");
        link.href = topic.url;
        link.textContent = topic.label;
        const badge = el("span", "exam-topic-badge");
        badge.textContent = fmt("exam_review_wrong", { wrong: topic.wrong, total: topic.total });
        item.append(link, badge);
        list.append(item);
      });
      review.append(list);
    } else {
      const none = el("p", "muted");
      none.textContent = T.exam_review_none;
      review.append(none);
    }
    result.append(review, retryButtons());
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
})();
