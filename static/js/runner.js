/* Brauzerda Python: Pyodide birinçi “Işga tuşiriş” bosilganda yuklanadi. */
(() => {
  "use strict";

  const runners = document.querySelectorAll("[data-runner]");
  if (!runners.length) return;

  const LANG = (window.YD && window.YD.lang) || document.documentElement.lang || "uz";
  const L = (uz, ru, en) => ({ uz, ru, en })[LANG] || uz;
  const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js";
  const TEXT = {
    prompt: L("Javobingizni kiriting:", "Введите ответ:", "Enter your answer:"),
    turtle: L("🐢 turtle moduli brauzerda işlamaydi. Uni “Toşbaqa rassom” ōyinida yoki kompyuteringizdagi Python’da sinab kōring.",
      "🐢 Модуль turtle не работает в браузере. Попробуйте его в игре «Черепаха-художник» или в Python на компьютере.",
      "🐢 The turtle module does not run in the browser. Try it in the “Turtle artist” game or in Python on your computer."),
    loading: L("Python yuklanmoqda (birinçi marta ~10 soniya)…", "Загружается Python (в первый раз ~10 секунд)…", "Loading Python (about 10 seconds the first time)…"),
    running: L("⏳ Bajarilmoqda…", "⏳ Выполняется…", "⏳ Running…"),
    silent: L("✓ Dastur bajarildi (ekranga heç narsa çiqarilmadi — print() qōşib kōring).",
      "✓ Программа выполнена (ничего не выведено — добавьте print()).",
      "✓ The program ran (nothing was printed — try adding print())."),
    lineError: L("{n}-qatorda xato: ", "Ошибка в строке {n}: ", "Error on line {n}: "),
    failed: L("Python’ni yuklab bōlmadi. Internet aloqasini tekşirib, qayta urinib kōring.",
      "Не удалось загрузить Python. Проверьте интернет и попробуйте снова.",
      "Could not load Python. Check your internet connection and try again."),
  };
  const HINTS = [
    [/NameError: name '(\w+)'/, (m) => L(`“${m[1]}” nomi topilmadi. Ōzgaruvçi oldin yaratilganmi? Nom tōḡri yozilganmi (katta-kiçik harf ham muhim)?`,
      `Имя «${m[1]}» не найдено. Создана ли переменная заранее? Правильно ли написано имя (регистр букв важен)?`,
      `The name “${m[1]}” was not found. Was the variable created first? Is it spelled correctly (capital letters matter)?`)],
    [/IndentationError/, () => L("Çekiniş (bōş joy) xatosi. if, for, while, def içidagi qatorlar 4 bōş joy bilan surilişi kerak.",
      "Ошибка отступа. Строки внутри if, for, while, def сдвигаются на 4 пробела.",
      "Indentation error. Lines inside if, for, while, and def must be indented by 4 spaces.")],
    [/was never closed/, () => L("Qavs yoki qōştirnoq yopilmagan.", "Скобка или кавычка не закрыта.", "A bracket or quote was never closed.")],
    [/unterminated string/, () => L("Matn qōştirnoq bilan yopilmagan.", "Строка не закрыта кавычкой.", "The string is missing its closing quote.")],
    [/expected ':'/, () => L("Qator oxirida ikki nuqta (:) yetişmayapti.", "В конце строки не хватает двоеточия (:).", "A colon (:) is missing at the end of the line.")],
    [/SyntaxError/, () => L("Yoziliş (sintaksis) xatosi. Qavslar, qōştirnoqlar va ikki nuqtalarni tekşiring.",
      "Синтаксическая ошибка. Проверьте скобки, кавычки и двоеточия.", "Syntax error. Check brackets, quotes, and colons.")],
    [/can only concatenate str/, () => L("Matnga son qōşib bōlmaydi. Sonni str() bilan matnga aylantiring.",
      "Нельзя сложить строку и число. Преобразуйте число через str().", "You can’t add a number to a string. Convert it with str().")],
    [/unsupported operand type/, () => L("Bu amalni bunday turdagi qiymatlar bilan bajarib bōlmaydi. int() yoki float() kerak bōlişi mumkin.",
      "Эту операцию нельзя выполнить с такими типами. Возможно, нужен int() или float().", "This operation doesn’t work with these types. You may need int() or float().")],
    [/ZeroDivisionError/, () => L("Nolga bōliş mumkin emas!", "Делить на ноль нельзя!", "You can’t divide by zero!")],
    [/IndexError/, () => L("Rōyxatda bunday indeks yōq. Esingizda bōlsin: indekslar 0 dan boşlanadi.",
      "В списке нет такого индекса. Помните: индексы начинаются с 0.", "There is no such index in the list. Remember: indexes start at 0.")],
    [/ValueError: invalid literal for int/, () => L("Bu matnni songa aylantirib bōlmaydi. Raqam kiritilganini tekşiring.",
      "Этот текст нельзя превратить в число. Проверьте, что введены цифры.", "This text can’t be turned into a number. Make sure you typed digits.")],
    [/TimeoutError/, () => L("Dastur juda uzoq işladi — ehtimol çeksiz sikl. Sikl şarti qaçondir False bōlişini tekşiring.",
      "Программа работала слишком долго — вероятно, бесконечный цикл. Проверьте, что условие цикла когда-то станет False.",
      "The program ran too long — probably an endless loop. Make sure the loop condition eventually becomes False.")],
    [/KeyboardInterrupt/, () => L("Kiritiş bekor qilindi.", "Ввод отменён.", "Input was cancelled.")],
  ];
  const PRELUDE = `
import builtins, sys, time
_yd_state = {"start": time.time(), "count": 0}

def _yd_input(prompt=""):
    answer = __yd_prompt(str(prompt))
    if answer is None:
        raise KeyboardInterrupt("cancelled")
    print(str(prompt) + str(answer))
    _yd_state["start"] = time.time()
    return str(answer)

def _yd_trace(frame, event, arg):
    _yd_state["count"] += 1
    if _yd_state["count"] % 2000 == 0 and time.time() - _yd_state["start"] > 5:
        raise TimeoutError("more than 5 seconds")
    return _yd_trace

def _yd_begin():
    _yd_state["start"] = time.time()
    _yd_state["count"] = 0
    builtins.input = _yd_input
    sys.settrace(_yd_trace)

def _yd_end():
    sys.settrace(None)
`;

  let pyodidePromise = null;
  function loadPython() {
    if (pyodidePromise) return pyodidePromise;
    pyodidePromise = new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = PYODIDE_URL;
      script.onload = () => window.loadPyodide().then(async (py) => {
        py.globals.set("__yd_prompt", (message) => window.prompt(message || TEXT.prompt, ""));
        await py.runPythonAsync(PRELUDE);
        resolve(py);
      }, reject);
      script.onerror = () => reject(new Error("load"));
      document.head.append(script);
    }).catch((error) => {
      pyodidePromise = null;
      throw error;
    });
    return pyodidePromise;
  }

  function line(output, text, className) {
    const span = document.createElement("span");
    if (className) span.className = className;
    span.textContent = text;
    output.append(span);
  }

  function explain(message) {
    const lines = message.trim().split("\n");
    const last = lines[lines.length - 1];
    // Içki (yordamçi) kod qatorlarini kōrsatmaslik uçun faqat foydalanuvçi kodi qatori olinadi
    const lineMatch = /TimeoutError|KeyboardInterrupt/.test(message) ? null : [...message.matchAll(/File "<exec>", line (\d+)/g)].pop();
    const found = HINTS.find(([pattern]) => pattern.test(message));
    return { last, hint: found ? found[1](message.match(found[0])) : null, line: lineMatch ? lineMatch[1] : null };
  }

  runners.forEach((runner) => {
    const editor = runner.querySelector(".runner-code");
    const output = runner.querySelector(".runner-output");
    const runButton = runner.querySelector("[data-run]");
    const original = editor.value;
    const fit = () => { editor.style.height = "auto"; editor.style.height = `${editor.scrollHeight + 4}px`; };
    fit();
    editor.addEventListener("input", fit);
    editor.addEventListener("keydown", (event) => {
      if (event.key === "Tab") {
        event.preventDefault();
        const { selectionStart: start, selectionEnd: end, value } = editor;
        editor.value = `${value.slice(0, start)}    ${value.slice(end)}`;
        editor.selectionStart = editor.selectionEnd = start + 4;
      } else if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
        event.preventDefault();
        runButton.click();
      }
    });
    runner.querySelector("[data-reset]").addEventListener("click", () => {
      editor.value = original;
      output.hidden = true;
      output.textContent = "";
      fit();
    });

    runButton.addEventListener("click", async () => {
      output.hidden = false;
      output.textContent = "";
      const code = editor.value;
      if (/^\s*(import\s+turtle|from\s+turtle)/m.test(code)) {
        line(output, TEXT.turtle, "info");
        return;
      }
      runButton.disabled = true;
      const label = runButton.textContent;
      if (!pyodidePromise) line(output, TEXT.loading, "info");
      try {
        const py = await loadPython();
        output.textContent = "";
        runButton.textContent = TEXT.running;
        await new Promise((resolve) => setTimeout(resolve, 20));
        let printed = false;
        py.setStdout({ batched: (text) => { printed = true; line(output, `${text}\n`); } });
        py.setStderr({ batched: (text) => line(output, `${text}\n`, "err") });
        const namespace = py.globals.get("dict")();
        try {
          py.runPython("_yd_begin()");
          await py.runPythonAsync(code, { globals: namespace });
          if (!printed) line(output, TEXT.silent, "info");
        } catch (error) {
          const info = explain(String(error.message || error));
          line(output, `${info.line ? TEXT.lineError.replace("{n}", info.line) : ""}${info.last}\n`, "err");
          if (info.hint) line(output, `💡 ${info.hint}\n`, "info");
        } finally {
          py.runPython("_yd_end()");
          namespace.destroy();
        }
      } catch {
        output.textContent = "";
        line(output, TEXT.failed, "err");
      } finally {
        runButton.disabled = false;
        runButton.textContent = label;
      }
    });
  });
})();
