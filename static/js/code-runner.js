/* C++ va Scratch kodlarini işga tuşiriş.
   C++  — wandbox.org onlayn kompilyatori orqali (kiritiş/cin bilan).
   Scratch — bloklar matnini talqin qilib, kiçik sahnada jonli bajaradi.
   Python (runner.js) bu faylga boḡliq emas. */
(() => {
  "use strict";

  const LANG = (window.YD && window.YD.lang) || document.documentElement.lang || "uz";
  const L = (uz, ru, en) => ({ uz, ru, en })[LANG] || uz;

  function line(output, text, className) {
    const span = document.createElement("span");
    if (className) span.className = className;
    span.textContent = text;
    output.append(span);
  }

  function setupEditor(editor, onRun) {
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
        onRun();
      }
    });
    return fit;
  }

  // =================================================================== C++
  const CPP = {
    url: "https://wandbox.org/api/compile.json",
    compilers: ["gcc-13.2.0", "gcc-head"],
    text: {
      compiling: L("⏳ Kompilyatsiya qilinmoqda va bajarilmoqda…", "⏳ Компиляция и выполнение…", "⏳ Compiling and running…"),
      silent: L("✓ Dastur bajarildi (ekranga heç narsa çiqarilmadi — cout << qōşib kōring).",
        "✓ Программа выполнена (ничего не выведено — добавьте cout <<).",
        "✓ The program ran (nothing was printed — try adding cout <<)."),
      compileError: L("❌ Kompilyatsiya xatosi:", "❌ Ошибка компиляции:", "❌ Compilation error:"),
      runtimeError: L("❌ Dastur xato bilan tugadi (kod {n}).", "❌ Программа завершилась с ошибкой (код {n}).", "❌ The program ended with an error (code {n})."),
      killed: L("⏱ Dastur juda uzoq işladi yoki tōxtatildi — ehtimol çeksiz sikl.",
        "⏱ Программа работала слишком долго или была остановлена — возможно, бесконечный цикл.",
        "⏱ The program ran too long or was stopped — probably an endless loop."),
      network: L("Onlayn kompilyatorga ulanib bōlmadi. Internet aloqasini tekşirib, qayta urinib kōring.",
        "Не удалось подключиться к онлайн-компилятору. Проверьте интернет и попробуйте снова.",
        "Could not reach the online compiler. Check your internet connection and try again."),
      needInput: L("💡 Kod cin orqali ma’lumot kutadi — yuqoridagi “Kiritiş” maydonini tōldiring.",
        "💡 Программа ждёт ввод через cin — заполните поле «Ввод» выше.",
        "💡 The program reads input with cin — fill in the “Input” box above."),
      cloud: L("☁️ C++ kodi wandbox.org onlayn kompilyatorida bajariladi.",
        "☁️ Код C++ выполняется в онлайн-компиляторе wandbox.org.",
        "☁️ C++ code runs on the wandbox.org online compiler."),
      lineError: L("{n}-qatorda: ", "Строка {n}: ", "Line {n}: "),
    },
    hints: [
      [/expected [^\n]*['‘];['’]/, () => L("Nuqtali vergul (;) yetişmayapti — kōpinça xato kōrsatilgan qatordan oldingi qator oxirida.",
        "Не хватает точки с запятой (;) — чаще всего в конце строки перед указанной.",
        "A semicolon (;) is missing — usually at the end of the line before the one shown.")],
      [/['‘](\w+)['’] was not declared/, (m) => L(`“${m[1]}” e’lon qilinmagan. Ōzgaruvçi turini (int, string…) yozdingizmi? #include va using namespace std bormi?`,
        `«${m[1]}» не объявлено. Указан ли тип переменной (int, string…)? Есть ли #include и using namespace std?`,
        `“${m[1]}” was not declared. Did you give the variable a type (int, string…)? Are #include and using namespace std there?`)],
      [/expected ['‘]?\}['’]? at end of input/, () => L("Figurali qavs } yopilmagan.", "Не закрыта фигурная скобка }.", "A curly brace } was never closed.")],
      [/missing terminating " character/, () => L("Matn qōştirnoq bilan yopilmagan.", "Строка не закрыта кавычкой.", "The string is missing its closing quote.")],
      [/no match for ['‘]operator(>>|<<)/, () => L("cin/cout bilan bu turdagi qiymatni ōqib/yozib bōlmaydi.", "cin/cout не умеют читать/писать значение такого типа.", "cin/cout cannot read or write a value of this type.")],
      [/division by zero/, () => L("Nolga bōliş mumkin emas!", "Делить на ноль нельзя!", "You can’t divide by zero!")],
    ],
  };

  async function compileCpp(code, stdin) {
    let lastError = null;
    for (const compiler of CPP.compilers) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 45000);
      try {
        const response = await fetch(CPP.url, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ compiler, code, stdin, options: "warning", "compiler-option-raw": "-std=c++17" }),
          signal: controller.signal,
        });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const result = await response.json();
        // Server vaqtinçalik band bōlsa (OCI xatosi) — keyingi kompilyator bilan qayta urinamiz
        if (/OCI runtime error|Resource temporarily unavailable/.test(result.compiler_message || "")) {
          lastError = new Error("busy");
          continue;
        }
        return result;
      } catch (error) {
        lastError = error;
      } finally {
        clearTimeout(timer);
      }
    }
    throw lastError || new Error("network");
  }

  function showCppResult(output, result, usesInput, stdin) {
    const compileErr = (result.compiler_error || "").trim();
    const status = String(result.status ?? "");
    if (compileErr && status !== "0") {
      line(output, `${CPP.text.compileError}\n`, "err");
      const errors = compileErr.split("\n").filter((row) => /error|xato/i.test(row));
      const shown = (errors.length ? errors : compileErr.split("\n")).slice(0, 6)
        .map((row) => row.replace(/^prog\.cc:(\d+):\d+:\s*(error:\s*)?/, (_, n) => CPP.text.lineError.replace("{n}", n)));
      line(output, `${shown.join("\n")}\n`, "err");
      const found = CPP.hints.find(([pattern]) => pattern.test(compileErr));
      if (found) line(output, `💡 ${found[1](compileErr.match(found[0]))}\n`, "info");
      return;
    }
    const out = result.program_output || "";
    if (out) line(output, out.endsWith("\n") ? out : `${out}\n`);
    const progErr = (result.program_error || "").trim();
    if (progErr) line(output, `${progErr}\n`, "err");
    if (result.signal) {
      line(output, `${CPP.text.killed}\n`, "err");
    } else if (status && status !== "0") {
      line(output, `${CPP.text.runtimeError.replace("{n}", status)}\n`, "err");
      const found = CPP.hints.find(([pattern]) => pattern.test(progErr));
      if (found) line(output, `💡 ${found[1](progErr.match(found[0]))}\n`, "info");
    } else if (!out && !progErr) {
      line(output, `${CPP.text.silent}\n`, "info");
    }
    if (usesInput && !stdin.trim()) line(output, `${CPP.text.needInput}\n`, "info");
  }

  document.querySelectorAll("[data-cpp-runner]").forEach((runner) => {
    const editor = runner.querySelector(".runner-code");
    const output = runner.querySelector(".runner-output");
    const runButton = runner.querySelector("[data-run]");
    const stdinBox = runner.querySelector("[data-stdin]");
    const original = editor.value;
    const fit = setupEditor(editor, () => runButton.click());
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
      const stdin = stdinBox ? stdinBox.value : "";
      const usesInput = /\bcin\s*>>|\bgetline\s*\(|\bscanf\s*\(/.test(code);
      runButton.disabled = true;
      const label = runButton.textContent;
      runButton.textContent = "⏳";
      line(output, `${CPP.text.compiling}\n`, "info");
      try {
        const result = await compileCpp(code, stdin);
        output.textContent = "";
        showCppResult(output, result, usesInput, stdin);
      } catch {
        output.textContent = "";
        line(output, `${CPP.text.network}\n`, "err");
      } finally {
        line(output, CPP.text.cloud, "info note");
        runButton.disabled = false;
        runButton.textContent = label;
      }
    });
  });

  // =================================================================== JAVASCRIPT
  // Kod sandbox iframe içida bajariladi: allow-scripts (+ prompt uçun allow-modals), lekin allow-same-origin YŌQ —
  // şuning uçun u sayt sahifasiga, cookie va localStorage’ga yeta olmaydi. Natijalar postMessage orqali keladi.
  const JS = {
    limit: 3000,
    text: {
      silent: L("✓ Dastur bajarildi (konsolga heç narsa çiqarilmadi — console.log() qōşib kōring).",
        "✓ Программа выполнена (в консоль ничего не выведено — добавьте console.log()).",
        "✓ The program ran (nothing was logged — try adding console.log())."),
      lineError: L("{n}-qatorda: ", "Строка {n}: ", "Line {n}: "),
      timeout: L("⏱ Dastur 3 soniyadan kōp işladi va tōxtatildi — ehtimol çeksiz sikl. Sikl şarti qaçondir false bōlişini tekşiring.",
        "⏱ Программа работала дольше 3 секунд и была остановлена — вероятно, бесконечный цикл. Проверьте, что условие цикла когда-то станет false.",
        "⏱ The program ran for more than 3 seconds and was stopped — probably an endless loop. Make sure the loop condition eventually becomes false."),
      cancel: L("⏹ Kiritiş bekor qilindi — dastur tōxtatildi.", "⏹ Ввод отменён — программа остановлена.", "⏹ Input was cancelled — the program stopped."),
      cancelHint: L("Javoblarni yuqoridagi “Kiritiş” maydoniga oldindan yozib qōyişingiz mumkin — har biri yangi qatorda.",
        "Ответы можно заранее написать в поле «Ввод» выше — каждый с новой строки.",
        "You can type the answers in the “Input” box above in advance — one per line."),
      failed: L("Kodni işga tuşirib bōlmadi.", "Не удалось запустить код.", "Could not run the code."),
    },
    hints: [
      [/^(\S+) is not defined|ReferenceError: (?:assignment to undeclared variable )?(\S+)/, (m) => {
        const name = (m[1] || m[2] || "").replace(/^["'‘“]|["'’”]$/g, "");
        return L(`“${name}” nomi topilmadi. Ōzgaruvçi let yoki const bilan e’lon qilinganmi? Nom tōḡri yozilganmi (katta-kiçik harf ham muhim)?`,
          `Имя «${name}» не найдено. Объявлена ли переменная через let или const? Правильно ли написано имя (регистр важен)?`,
          `The name “${name}” was not found. Was the variable declared with let or const? Is it spelled correctly (capital letters matter)?`);
      }],
      [/before initialization|can't access lexical declaration/, () => L("Ōzgaruvçi e’lon qilinişidan oldin işlatilgan. let/const qatorini yuqoriroqqa kōçiring.",
        "Переменная использована до объявления. Перенесите строку с let/const выше.", "The variable is used before it is declared. Move the let/const line higher.")],
      [/Assignment to constant|invalid assignment to const/, () => L("const bilan e’lon qilingan ōzgaruvçini ōzgartirib bōlmaydi — uning ōrniga let işlating.",
        "Переменную, объявленную через const, нельзя изменить — используйте let.", "A variable declared with const can’t be changed — use let instead.")],
      [/is not a function/, () => L("Bu nom funksiya emas. Nom tōḡri yozilganmi yoki () qavslar ortiqçami?",
        "Это имя — не функция. Правильно ли оно написано, не лишние ли скобки ()?", "This name is not a function. Is it spelled correctly, or are the () brackets extra?")],
      [/Cannot read propert|Cannot set propert|is undefined|is null|has no properties/, () => L("undefined yoki null qiymatning xossasiga murojaat qilindi. Ōzgaruvçiga qiymat berilganini tekşiring.",
        "Обращение к свойству undefined или null. Проверьте, что переменной присвоено значение.", "A property of undefined or null was used. Check that the variable has a value.")],
      [/missing \) after argument list|missing \) in parenthetical/, () => L("Qavs ) yopilmagan.", "Не закрыта скобка ).", "A bracket ) was never closed.")],
      [/Unexpected end of input|missing \} |expected expression, got end of script/, () => L("Qavs yoki figurali qavs } yopilmagan.",
        "Не закрыта скобка или фигурная скобка }.", "A bracket or curly brace } was never closed.")],
      [/Invalid or unexpected token|unterminated string|unescaped line break|illegal character/, () => L("Notōḡri belgi yoki qōştirnoq yopilmagan.",
        "Неверный символ или незакрытая кавычка.", "An invalid character or an unclosed quote.")],
      [/Unexpected (identifier|token|string|number)|unexpected token|missing ; before statement/, () => L("Yoziliş (sintaksis) xatosi: vergul, nuqtali vergul, qavs yoki operator tuşib qolgan bōlişi mumkin.",
        "Синтаксическая ошибка: возможно, пропущены запятая, точка с запятой, скобка или оператор.", "Syntax error: a comma, semicolon, bracket, or operator may be missing.")],
      [/Maximum call stack|too much recursion/, () => L("Funksiya ōzini çeksiz çaqiryapti — rekursiyaning tugaş şartini tekşiring.",
        "Функция бесконечно вызывает сама себя — проверьте условие выхода из рекурсии.", "A function keeps calling itself forever — check the recursion’s stopping condition.")],
    ],
  };

  // srcdoc iframe sahifaning CSP siyosatini meros oladi: nonce’siz skript jimgina bloklanadi.
  // Şuning uçun sandbox skriptlariga sahifaning nonce’i beriladi (u har sōrovda yangilanadi).
  const PAGE_NONCE = document.querySelector("script[nonce]")?.nonce || "";
  const SANDBOX_SCRIPT = `<script nonce="${PAGE_NONCE}">`;

  // Sandbox içidagi yordamçi: console, prompt, alert va xatolarni ota sahifaga yuboradi.
  // DIQQAT: bu funksiya matn sifatida (toString) iframe’ga kōçiriladi — taşqi ōzgaruvçilarga murojaat qilmasin.
  function ydHarness(cfg) {
    var send = function (type, data) {
      var msg = { ydjs: cfg.token, type: type };
      for (var k in data) msg[k] = data[k];
      parent.postMessage(msg, "*");
    };
    var stack = [];
    function fmt(v, depth, top) {
      var t = typeof v;
      if (v === null) return "null";
      if (t === "undefined") return "undefined";
      if (t === "string") return top ? v : JSON.stringify(v);
      if (t === "bigint") return v + "n";
      if (t === "number" || t === "boolean") return Object.is(v, -0) ? "-0" : String(v);
      if (t === "symbol") return v.toString();
      if (t === "function") return "ƒ " + (v.name || "anonymous") + "()";
      if (v instanceof Error) return v.name + ": " + v.message;
      if (v instanceof Date) return isNaN(v) ? "Invalid Date" : v.toISOString();
      if (v instanceof RegExp) return String(v);
      if (stack.indexOf(v) >= 0) return "[Circular]";
      if (depth > 3) return Array.isArray(v) ? "[…]" : "{…}";
      stack.push(v);
      try {
        if (Array.isArray(v)) return "[" + v.map(function (x) { return fmt(x, depth + 1); }).join(", ") + "]";
        if (v instanceof Map) return "Map(" + v.size + ") {" + Array.from(v).map(function (e) { return fmt(e[0], depth + 1) + " => " + fmt(e[1], depth + 1); }).join(", ") + "}";
        if (v instanceof Set) return "Set(" + v.size + ") {" + Array.from(v).map(function (x) { return fmt(x, depth + 1); }).join(", ") + "}";
        var keys = Object.keys(v);
        if (!keys.length) return "{}";
        return "{ " + keys.map(function (k) { return (/^[A-Za-z_$][\w$]*$/.test(k) ? k : JSON.stringify(k)) + ": " + fmt(v[k], depth + 1); }).join(", ") + " }";
      } finally {
        stack.pop();
      }
    }
    var args = function (list) { return Array.prototype.map.call(list, function (a) { return fmt(a, 0, true); }).join(" "); };
    ["log", "info", "warn", "error", "debug"].forEach(function (level) {
      console[level] = function () { send("console", { level: level, text: args(arguments) }); };
    });
    console.table = function (data) { send("console", { level: "log", text: fmt(data, 0, true) }); };
    console.clear = function () { send("clear", {}); };

    var inputs = cfg.inputs.slice();
    var start = Date.now();
    var tripped = false;
    window.__yd_guard = function () {
      if (tripped || Date.now() - start > cfg.limit) { tripped = true; throw new Error("__YD_TIMEOUT__"); }
    };
    var ask = function (native, message, fallback) {
      var t = Date.now();
      var answer;
      try { answer = native(message, fallback); } catch (e) { answer = null; }
      if (Date.now() - t > 250) start = Date.now(); // foydalanuvçi javob yozgan vaqt hisoblanmaydi
      return answer;
    };
    var nativePrompt = window.prompt.bind(window);
    var nativeConfirm = window.confirm.bind(window);
    window.prompt = function (message, value) {
      var question = message === undefined ? "" : String(message);
      var answer = inputs.length ? inputs.shift() : ask(nativePrompt, question, value === undefined ? "" : String(value));
      send("prompt", { question: question, answer: answer });
      if (answer === null) { tripped = true; throw new Error("__YD_CANCEL__"); }
      return answer;
    };
    window.confirm = function (message) {
      var answer = !!ask(nativeConfirm, String(message));
      send("confirm", { question: String(message), answer: answer });
      return answer;
    };
    window.alert = function (message) { send("alert", { text: fmt(message === undefined ? "" : message, 0, true) }); };
    window.onerror = function (message, source, line, column, error) {
      send("error", { name: (error && error.name) || "", message: (error && error.message) || String(message), line: line || 0 });
      return true;
    };
    window.addEventListener("unhandledrejection", function (event) {
      var r = event.reason;
      send("error", { name: (r && r.name) || "", message: (r && r.message) || String(r), line: 0 });
    });
  }

  // Sikllarga vaqt tekşiruvi (__yd_guard) qōşiladi. Hammasi ōşa qatorda — xato qator raqamlari ōzgarmaydi.
  function protectLoops(src) {
    const n = src.length;
    const RX_PREV = "(,=:[!&|?{};+-*%<>~^";
    const RX_KW = new Set(["return", "typeof", "case", "do", "else", "in", "of", "new", "delete", "void", "throw", "yield", "await"]);
    const skipQuoted = (j, q) => {
      j += 1;
      while (j < n && src[j] !== q) {
        if (src[j] === "\\") j += 2;
        else if (q === "`" && src[j] === "$" && src[j + 1] === "{") j = skipBlock(j + 1, "{", "}");
        else j += 1;
      }
      return j + 1;
    };
    const skipComment = (j) => {
      if (src.startsWith("//", j)) { const e = src.indexOf("\n", j); return e < 0 ? n : e; }
      if (src.startsWith("/*", j)) { const e = src.indexOf("*/", j + 2); return e < 0 ? n : e + 2; }
      return j;
    };
    function skipBlock(j, open, close) {
      let depth = 0;
      while (j < n) {
        const c = src[j];
        if (c === '"' || c === "'" || c === "`") { j = skipQuoted(j, c); continue; }
        const k = skipComment(j);
        if (k !== j) { j = k; continue; }
        if (c === open) depth += 1;
        else if (c === close) { depth -= 1; if (!depth) return j + 1; }
        j += 1;
      }
      return n;
    }
    const skipSpace = (j) => {
      for (;;) {
        while (j < n && /\s/.test(src[j])) j += 1;
        const k = skipComment(j);
        if (k === j) return j;
        j = k;
      }
    };
    let out = "";
    let i = 0;
    let last = "";
    while (i < n) {
      const c = src[i];
      const k = skipComment(i);
      if (k !== i) { out += src.slice(i, k); i = k; continue; }
      if (c === '"' || c === "'" || c === "`") { const j = skipQuoted(i, c); out += src.slice(i, j); i = j; last = "v"; continue; }
      if (c === "/" && (RX_PREV.includes(last) || RX_KW.has(last) || last === "")) {
        let j = i + 1;
        let cls = false;
        while (j < n && src[j] !== "\n") {
          if (src[j] === "\\") { j += 2; continue; }
          if (src[j] === "[") cls = true;
          else if (src[j] === "]") cls = false;
          else if (src[j] === "/" && !cls) break;
          j += 1;
        }
        j += 1;
        while (j < n && /[a-z]/i.test(src[j])) j += 1;
        out += src.slice(i, j);
        i = j;
        last = "v";
        continue;
      }
      if (/[A-Za-z_$]/.test(c)) {
        let j = i;
        while (j < n && /[\w$]/.test(src[j])) j += 1;
        const word = src.slice(i, j);
        if ((word === "for" || word === "while") && last !== ".") {
          const p = skipSpace(j);
          if (src[p] === "(") {
            const q = skipSpace(skipBlock(p, "(", ")"));
            if (src[q] === "{") { out += `${src.slice(i, q + 1)}__yd_guard();`; i = q + 1; last = "{"; continue; }
          }
        } else if (word === "do" && last !== ".") {
          const p = skipSpace(j);
          if (src[p] === "{") { out += `${src.slice(i, p + 1)}__yd_guard();`; i = p + 1; last = "{"; continue; }
        }
        out += word;
        i = j;
        last = word;
        continue;
      }
      out += c;
      if (!/\s/.test(c)) last = c;
      i += 1;
    }
    return out;
  }

  function explainJs(name, message) {
    const full = `${name ? `${name}: ` : ""}${message}`.replace(/^Uncaught /, "");
    const found = JS.hints.find(([pattern]) => pattern.test(message) || pattern.test(full));
    return { full, hint: found ? found[1](message.match(found[0]) || full.match(found[0])) : null };
  }

  document.querySelectorAll("[data-js-runner]").forEach((runner) => {
    const editor = runner.querySelector(".runner-code");
    const output = runner.querySelector(".runner-output");
    const runButton = runner.querySelector("[data-run]");
    const inputBox = runner.querySelector("[data-stdin]");
    const original = editor.value;
    const fit = setupEditor(editor, () => runButton.click());
    let frame = null;
    let token = "";
    let offset = 0;
    let codeLines = 0;
    let printed = false;
    let finished = false;
    let safety = null;

    const finish = () => {
      if (finished) return;
      finished = true;
      clearTimeout(safety);
      runButton.disabled = false;
      setTimeout(() => {
        if (!printed && token) line(output, `${JS.text.silent}\n`, "info");
      }, 600);
    };

    window.addEventListener("message", (event) => {
      const data = event.data;
      if (!frame || event.source !== frame.contentWindow || !data || data.ydjs !== token) return;
      if (data.type === "done") { finish(); return; }
      printed = true;
      if (data.type === "console") {
        line(output, `${data.text}\n`, { warn: "warn", error: "err" }[data.level] || "");
      } else if (data.type === "clear") {
        output.textContent = "";
      } else if (data.type === "prompt") {
        line(output, `❓ ${data.question} `, "io");
        line(output, `${data.answer === null ? "—" : data.answer}\n`, "you");
      } else if (data.type === "confirm") {
        line(output, `❓ ${data.question} → ${data.answer ? "OK" : "✕"}\n`, "io");
      } else if (data.type === "alert") {
        line(output, `🔔 ${data.text}\n`, "alert");
      } else if (data.type === "error") {
        if (data.message === "__YD_TIMEOUT__") { line(output, `${JS.text.timeout}\n`, "err"); finish(); return; }
        if (data.message === "__YD_CANCEL__") {
          line(output, `${JS.text.cancel}\n`, "err");
          line(output, `💡 ${JS.text.cancelHint}\n`, "info");
          finish();
          return;
        }
        const info = explainJs(data.name, data.message);
        const userLine = data.line - offset;
        const where = userLine >= 1 && userLine <= codeLines ? JS.text.lineError.replace("{n}", userLine) : "";
        line(output, `❌ ${where}${info.full}\n`, "err");
        if (info.hint) line(output, `💡 ${info.hint}\n`, "info");
      }
    });

    runner.querySelector("[data-reset]").addEventListener("click", () => {
      editor.value = original;
      output.hidden = true;
      output.textContent = "";
      frame?.remove();
      frame = null;
      fit();
    });

    runButton.addEventListener("click", () => {
      frame?.remove();
      output.hidden = false;
      output.textContent = "";
      printed = false;
      finished = false;
      token = `yd${Math.random().toString(36).slice(2)}${Date.now().toString(36)}`;
      const code = editor.value;
      codeLines = code.split("\n").length;
      let body;
      try {
        body = protectLoops(code);
      } catch {
        body = code;
      }
      const inputs = inputBox && inputBox.value.trim() ? inputBox.value.replace(/\r/g, "").replace(/\n+$/, "").split("\n") : [];
      const cfg = JSON.stringify({ token, limit: JS.limit, inputs }).replace(/</g, "\\u003c");
      const prefix = `<!doctype html><html><head><meta charset="utf-8">${SANDBOX_SCRIPT}(${ydHarness})(${cfg});</script></head><body>${SANDBOX_SCRIPT}`;
      offset = (prefix.match(/\n/g) || []).length;
      const safe = body.replace(/<\/(script)/gi, "<\\/$1").replace(/<!--/g, "<\\!--");
      frame = document.createElement("iframe");
      frame.className = "js-sandbox";
      frame.setAttribute("sandbox", "allow-scripts allow-modals");
      frame.setAttribute("aria-hidden", "true");
      frame.setAttribute("tabindex", "-1");
      frame.srcdoc = `${prefix}${safe}\n</script>${SANDBOX_SCRIPT}parent.postMessage({ ydjs: ${JSON.stringify(token)}, type: "done" }, "*");</script></body></html>`;
      runButton.disabled = true;
      // Zaxira: “done” kelmasa ham tugma qayta bosiladigan bōlsin (masalan, foydalanuvçi prompt’ga uzoq javob yozsa)
      safety = setTimeout(() => { runButton.disabled = false; }, 8000);
      frame.addEventListener("error", () => { line(output, `${JS.text.failed}\n`, "err"); finish(); });
      // Sahifa yuklandi-yu, birorta xabar kelmadi — skript bloklangan: bōş oyna ōrniga xabar çiqadi
      const current = frame;
      frame.addEventListener("load", () => setTimeout(() => {
        if (frame !== current || finished || printed) return;
        printed = true;
        line(output, `${JS.text.failed}\n`, "err");
        finish();
      }, 1000));
      runner.append(frame);
    });
  });

  // =================================================================== SCRATCH
  const scratchBoxes = document.querySelectorAll("[data-scratch]");
  if (!scratchBoxes.length) return;

  const ST = {
    done: L("✓ Dastur tugadi.", "✓ Программа завершена.", "✓ The program finished."),
    stopped: L("⏹ Tōxtatildi.", "⏹ Остановлено.", "⏹ Stopped."),
    waiting: L("⌨️ Dastur hodisalarni kutyapti: sahnani bosing, tugmalarni bosing yoki “Tōxtatiş”ni bosing.",
      "⌨️ Программа ждёт событий: нажимайте на сцену и клавиши или нажмите «Стоп».",
      "⌨️ The program is waiting for events: click the stage, press keys, or press “Stop”."),
    timeout: L("⏱ Dastur 2 daqiqadan kōp işladi va tōxtatildi.", "⏱ Программа работала больше 2 минут и была остановлена.",
      "⏱ The program ran for more than 2 minutes and was stopped."),
    skipped: L("⚠️ Bu blok sahnada bajarilmaydi, ōtkazib yuborildi: ", "⚠️ Этот блок не выполняется на сцене, пропущен: ",
      "⚠️ This block can’t run on the stage, skipped: "),
    error: L("❌ Xato: ", "❌ Ошибка: ", "❌ Error: "),
    answer: L("Javob", "Ответ", "Answer"),
    log: L("Natija", "Результат", "Output"),
    vars: L("Ōzgaruvçilar", "Переменные", "Variables"),
    noScript: L("Bu yerda bajariladigan blok yōq.", "Здесь нет блоков для выполнения.", "There are no blocks to run here."),
  };

  // ------------------------------------------------------------ matnni tahlil qiliş
  // Blok matni: `qiymat`, “matn”, (ifoda), [tanlov]. Ular ⟦n⟧ belgisi bilan almaştiriladi.
  const PAIRS = { "(": ")", "“": "”", "«": "»", "`": "`", "[": "]", '"': '"' };
  function parseText(src) {
    let skel = "";
    const slots = [];
    let i = 0;
    while (i < src.length) {
      const c = src[i];
      if (c in PAIRS) {
        const close = PAIRS[c];
        let j = i + 1;
        let depth = 1;
        if (c === "(") {
          while (j < src.length && depth) {
            const d = src[j];
            if (d === "`" || d === "“" || d === "«" || d === '"') {
              const end = src.indexOf(PAIRS[d], j + 1);
              j = end < 0 ? src.length : end + 1;
              continue;
            }
            if (d === "(") depth += 1;
            else if (d === ")") depth -= 1;
            j += 1;
          }
          if (depth) { skel += c; i += 1; continue; } // juftsiz qavs — oddiy belgi
          const inner = parseText(src.slice(i + 1, j - 1));
          slots.push({ k: "grp", skel: inner.skel, slots: inner.slots, raw: src.slice(i + 1, j - 1) });
        } else {
          const end = src.indexOf(close, i + 1);
          if (end < 0) { skel += c; i += 1; continue; }
          const value = src.slice(i + 1, end);
          slots.push({ k: c === "[" ? "drop" : "lit", v: value, raw: value });
          j = end + 1;
        }
        skel += `⟦${slots.length - 1}⟧`;
        i = j;
        continue;
      }
      skel += c;
      i += 1;
    }
    return { skel: normalize(skel), slots };
  }

  function normalize(text) {
    return text
      .replace(/️|‍/g, "")
      .replace(/[−–]/g, "-").replace(/×/g, "*").replace(/÷/g, "/")
      .replace(/[’‘ʻʼ]/g, "'")
      .replace(/^[\s💬⏱🔁🔴⭐👆🟢✔🏠🔊]+/u, "")
      .replace(/\s+/g, " ")
      .trim();
  }

  // ------------------------------------------------------------ qiymatlar
  const isNum = (v) => typeof v === "number" || (typeof v === "string" && v.trim() !== "" && !Number.isNaN(Number(v.trim())));
  const toNum = (v) => {
    if (typeof v === "number") return v;
    if (typeof v === "boolean") return v ? 1 : 0;
    return isNum(v) ? Number(String(v).trim()) : 0;
  };
  const toStr = (v) => {
    if (typeof v === "number") {
      if (!Number.isFinite(v)) return String(v);
      return String(Number.isInteger(v) ? v : Number(v.toFixed(6)));
    }
    if (typeof v === "boolean") return v ? "true" : "false";
    if (Array.isArray(v)) return v.map(toStr).join(v.every((x) => toStr(x).length === 1) ? "" : " ");
    return String(v ?? "");
  };
  const truthy = (v) => {
    if (typeof v === "boolean") return v;
    if (typeof v === "number") return v !== 0;
    const s = toStr(v).trim().toLowerCase();
    return s !== "" && s !== "false" && s !== "0";
  };
  function compare(a, b) {
    if (isNum(a) && isNum(b)) return toNum(a) - toNum(b);
    const x = toStr(a).toLowerCase();
    const y = toStr(b).toLowerCase();
    return x < y ? -1 : x > y ? 1 : 0;
  }
  const keyOf = (name) => toStr(name).trim().toLowerCase();

  // ------------------------------------------------------------ til jadvallari
  const WORDS = {
    uz: { or: " yoki ", and: " va ", answer: ["javob"], empty: ["bōş", "bo'sh"] },
    ru: { or: " или ", and: " и ", answer: ["ответ"], empty: ["пусто", "пустая строка"] },
    en: { or: " or ", and: " and ", answer: ["answer"], empty: ["empty"] },
  };

  // Ifoda “reporter”lari: [regex, (m, ev, rt, ctx) => qiymat]
  const REPORTERS = {
    uz: [
      [/^(.+?) ning (.+?)[- ]elementi$/, (m, ev, rt) => rt.item(m[1], ev(m[2]))],
      [/^(.+) uzunligi$/, (m, ev, rt) => rt.lengthOf(m[1], ev)],
      [/^(.+) dan (.+) gaça tasodifiy(?: son)?$/, (m, ev) => random(ev(m[1]), ev(m[2]))],
      [/^(.+) içida (.+?) bormi\??$/, (m, ev, rt) => rt.contains(m[1], ev(m[2]), ev)],
      [/^(.+) dagi (.+) ning ōrni$/, (m, ev, rt) => rt.indexOf(m[1], ev(m[2]))],
      [/^(.+) ning kvadrat ildizi$/, (m, ev) => Math.sqrt(toNum(ev(m[1])))],
      [/^x pozitsiyasi$/, (m, ev, rt) => Math.round(rt.sprite.x)],
      [/^y pozitsiyasi$/, (m, ev, rt) => Math.round(rt.sprite.y)],
      [/^yōnaliş$/, (m, ev, rt) => rt.sprite.dir],
      [/kōrsatkiçiga tegsa$|kōrsatkiçiga tegdimi\??$/, (m, ev, rt) => rt.mouseOnSprite()],
      [/^(.+) rangga teg(?:sa|dimi)\??$/, () => false],
      [/^(.+?) ga teg(?:dimi|yaptimi|sa)\??$/, (m, ev, rt) => rt.touching(m[1], ev)],
      [/^(.+?) (?:tugmasi )?bosilgan(?:mi)?\??$/, (m, ev, rt) => rt.keyDown(m[1], ev)],
      [/^taymer$/, (m, ev, rt) => rt.timer()],
    ],
    ru: [
      [/^элемент (.+?) (?:из|в) (.+)$/, (m, ev, rt) => rt.item(m[2], ev(m[1]))],
      [/^длина (.+)$/, (m, ev, rt) => rt.lengthOf(m[1], ev)],
      [/^(?:выдать )?случайное от (.+) до (.+)$/, (m, ev) => random(ev(m[1]), ev(m[2]))],
      [/^(.+) содержит (.+?) ?\??$/, (m, ev, rt) => rt.contains(m[1], ev(m[2]), ev)],
      [/^номер (.+) в (.+)$/, (m, ev, rt) => rt.indexOf(m[2], ev(m[1]))],
      [/^квадратный корень (?:из )?(.+)$/, (m, ev) => Math.sqrt(toNum(ev(m[1])))],
      [/^положение x$/, (m, ev, rt) => Math.round(rt.sprite.x)],
      [/^положение y$/, (m, ev, rt) => Math.round(rt.sprite.y)],
      [/^направление$/, (m, ev, rt) => rt.sprite.dir],
      [/^касается указателя мыши\??$/, (m, ev, rt) => rt.mouseOnSprite()],
      [/^касается цвета/, () => false],
      [/^касается (.+?) ?\??$/, (m, ev, rt) => rt.touching(m[1], ev)],
      [/^клавиша (.+?) нажата\??$/, (m, ev, rt) => rt.keyDown(m[1], ev)],
      [/^таймер$/, (m, ev, rt) => rt.timer()],
    ],
    en: [
      [/^item # of (.+) in (.+)$/, (m, ev, rt) => rt.indexOf(m[2], ev(m[1]))],
      [/^item (.+?) of (.+)$/, (m, ev, rt) => rt.item(m[2], ev(m[1]))],
      [/^length of (.+)$/, (m, ev, rt) => rt.lengthOf(m[1], ev)],
      [/^pick random (.+) to (.+)$/, (m, ev) => random(ev(m[1]), ev(m[2]))],
      [/^(.+) contains (.+?) ?\??$/, (m, ev, rt) => rt.contains(m[1], ev(m[2]), ev)],
      [/^sqrt of (.+)$/, (m, ev) => Math.sqrt(toNum(ev(m[1])))],
      [/^x position$/, (m, ev, rt) => Math.round(rt.sprite.x)],
      [/^y position$/, (m, ev, rt) => Math.round(rt.sprite.y)],
      [/^direction$/, (m, ev, rt) => rt.sprite.dir],
      [/^touching mouse-pointer\??$/, (m, ev, rt) => rt.mouseOnSprite()],
      [/^touching colou?r/, () => false],
      [/^touching (.+?) ?\??$/, (m, ev, rt) => rt.touching(m[1], ev)],
      [/^key (.+?) pressed\??$/, (m, ev, rt) => rt.keyDown(m[1], ev)],
      [/^timer$/, (m, ev, rt) => rt.timer()],
    ],
  };
  const JOIN = {
    uz: (s) => { const m = s.match(/^(.+) ni birlaştir(?:iş)?$/); return m ? m[1].split(" va ") : null; },
    ru: (s) => { const m = s.match(/^объединить (.+)$/); return m ? (m[1].includes(" и ") ? m[1].split(" и ") : m[1].split(" ")) : null; },
    en: (s) => { const m = s.match(/^join (.+)$/); return m ? (m[1].includes(" and ") ? m[1].split(" and ") : m[1].split(" ")) : null; },
  };
  const NOT = { uz: /^(.+) emas$/, ru: /^не (.+)$/, en: /^not (.+)$/ };

  function random(a, b) {
    let x = toNum(a);
    let y = toNum(b);
    if (x > y) [x, y] = [y, x];
    const decimal = !Number.isInteger(x) || !Number.isInteger(y) || /\./.test(toStr(a) + toStr(b));
    return decimal ? x + Math.random() * (y - x) : Math.floor(x + Math.random() * (y - x + 1));
  }

  // Bayonot (statement) jadvali: kategoriya → [[regex, amal]]
  const S = (re, op) => [re, op];
  const STATEMENTS = {
    uz: {
      control: [
        S(/^(.+) bōlgunça takrorla(?:ş)?$/, "until"),
        S(/^(.+) marta takrorla(?:ş)?$/, "repeat"),
        S(/^doimo(?: takrorla(?:ş)?)?$/, "forever"),
        S(/^agar (.+) bōlsa$/, "if"),
        S(/^aks holda$/, "else"),
        S(/^(.+) soniya kut$/, "wait"),
        S(/^(?:hammasini tōxtat|tamom)$/, "stop"),
      ],
      looks: [
        S(/^(.+) ni (.+) soniya de$/, "sayFor"),
        S(/^(.+) de (.+) soniya$/, "sayFor"),
        S(/^(.+) deb yoz$/, "say"),
        S(/^(.+) de$/, "say"),
        S(/^kōrsat$/, "show"),
        S(/^yaşir$/, "hide"),
        S(/^fonni (.+) ga almaştir$/, "backdrop"),
        S(/^(?:keyingi kostyum|(.+) kostyumiga ōt)$/, "costume"),
        S(/effektini (.+) ga ōzgartir$/, "effect"),
        S(/^ōlçamni (.+?) ?% ga tenglaş$/, "size"),
      ],
      motion: [
        S(/^(.+) qadam yur(?:iş)?$/, "move"),
        S(/^↻ (.+) marta ōngga buril$/, "turnRightJr"),
        S(/^↻ (.+) gradus(?:ga)? buril(?:iş)?$/, "turnRight"),
        S(/^↺ (.+) gradus(?:ga)? buril(?:iş)?$/, "turnLeft"),
        S(/^↱ ōngga buril$/, "turnRight90"),
        S(/^x: (.+) y: (.+) ga (?:ōt|boriş)$/, "goto"),
        S(/^x ni (.+) ga ōzgartir(?:iş)?$/, "changeX"),
        S(/^y ni (.+) ga ōzgartir(?:iş)?$/, "changeY"),
        S(/^x ni (.+) ga tenglaş$/, "setX"),
        S(/^y ni (.+) ga tenglaş$/, "setY"),
        S(/^➡ (.+) qadam ōngga yur$/, "jrRight"),
        S(/^⬅ (.+) qadam çapga yur$/, "jrLeft"),
        S(/^⬆ (.+) qadam oldinga$/, "jrUp"),
        S(/^⤴ (?:(.+) marta )?sakra$/, "jump"),
      ],
      sensing: [S(/^(.+?) deb sōra(?:ş)?(?: va kut(?:iş)?)?$/, "ask")],
      sound: [
        S(/^(.+) tovuşini (oxirigaça )?çal$/, "sound"),
        S(/^(.+?) ovozini çiqar$/, "sound"),
      ],
      variables: [
        S(/^(.+?) ning (.+?)[- ]elementini (.+) bilan almaştiriş$/, "replaceItem"),
        S(/^(.+?) ni (.+) ga (?:tenglaş|ōrnat)$/, "setVar"),
        S(/^(.+?) ni (.+) ga ōzgartir(?:iş)?$/, "changeVar"),
        S(/^(.+) ni (\S+) ga qōş(?:iş)?$/, "addToList"),
        S(/^(.+) rōyxatini tozalaş$/, "clearList"),
        S(/^(.+) dan hammasini ōçir$/, "clearList"),
      ],
      pen: [
        S(/^qalamni tuşir(?:iş)?$/, "penDown"),
        S(/^qalamni kōtar(?:iş)?$/, "penUp"),
        S(/^hammasini (?:tozalaş|ōçir)$/, "penClear"),
        S(/^qalam rangini (.+) ga tenglaş$/, "penColor"),
        S(/^qalam rangini (.+) ga ōzgartiriş$/, "penColorBy"),
        S(/^qalam ōlçamini (.+) ga tenglaş$/, "penSize"),
      ],
      event: [
        S(/^(.+) ni yubor va kut$/, "broadcastWait"),
        S(/^(.+) ni yubor$/, "broadcast"),
      ],
    },
    ru: {
      control: [
        S(/^повторять,? пока не (.+)$/, "until"),
        S(/^повторять всегда$/, "forever"),
        S(/^повторить (.+?) раза?$/, "repeat"),
        S(/^если (.+?),? то$/, "if"),
        S(/^иначе$/, "else"),
        S(/^ждать (.+) секунд[ауы]?$/, "wait"),
        S(/^(?:стоп все|конец)$/, "stop"),
      ],
      looks: [
        S(/^(?:сказать|говорить) (.+) (\S+) секунд[ауы]?$/, "sayFor"),
        S(/^(?:сказать|говорить|написать) (.+)$/, "say"),
        S(/^показаться$/, "show"),
        S(/^спрятаться$/, "hide"),
        S(/^сменить фон на (.+)$/, "backdrop"),
        S(/^(?:следующий костюм|сменить костюм на (.+))$/, "costume"),
        S(/^изменить эффект (?:.+?) на (.+)$/, "effect"),
        S(/^установить размер (.+?) ?%$/, "size"),
      ],
      motion: [
        S(/^идти (.+) шаг(?:а|ов)?$/, "move"),
        S(/^↻ повернуть направо на (.+)$/, "turnRightJr"),
        S(/^(?:↻ повернуть|повернуть ↻) на (.+?)(?: градус(?:ов|а)?)?$/, "turnRight"),
        S(/^(?:↺ повернуть|повернуть ↺) на (.+?)(?: градус(?:ов|а)?)?$/, "turnLeft"),
        S(/^↱ повернуть направо$/, "turnRight90"),
        S(/^перейти в x: (.+) y: (.+)$/, "goto"),
        S(/^изменить x на (.+)$/, "changeX"),
        S(/^изменить y на (.+)$/, "changeY"),
        S(/^установить x в (.+)$/, "setX"),
        S(/^установить y в (.+)$/, "setY"),
        S(/^➡ шагнуть вправо на (.+)$/, "jrRight"),
        S(/^⬅ шагнуть влево на (.+)$/, "jrLeft"),
        S(/^⬆ вперёд на (.+)$/, "jrUp"),
        S(/^⤴ прыгнуть(?: (.+) раза?)?$/, "jump"),
      ],
      sensing: [S(/^спросить (.+?)(?: и ждать)?$/, "ask")],
      sound: [
        S(/^(?:включить звук|играть звук) (.+?)( до конца)?$/, "sound"),
        S(/^издать звук (.+)$/, "sound"),
      ],
      variables: [
        S(/^заменить элемент (.+?) в (.+?) на (.+)$/, "replaceItemRu"),
        S(/^задать (.+?) значение (.+)$/, "setVar"),
        S(/^изменить (.+?) на (.+)$/, "changeVar"),
        S(/^добавить (.+) в (\S+)$/, "addToList"),
        S(/^удалить всё из (.+)$/, "clearList"),
      ],
      pen: [
        S(/^опустить перо$/, "penDown"),
        S(/^поднять перо$/, "penUp"),
        S(/^(?:очистить|стереть) всё$/, "penClear"),
        S(/^(?:задать|установить) цвет пера (?:на )?(.+)$/, "penColor"),
        S(/^изменить цвет пера на (.+)$/, "penColorBy"),
        S(/^(?:задать|установить) размер пера (?:на )?(.+)$/, "penSize"),
      ],
      event: [
        S(/^передать (.+) и ждать$/, "broadcastWait"),
        S(/^передать (.+)$/, "broadcast"),
      ],
    },
    en: {
      control: [
        S(/^repeat until (.+)$/, "until"),
        S(/^forever$/, "forever"),
        S(/^repeat (.+)$/, "repeat"),
        S(/^if (.+) then$/, "if"),
        S(/^else$/, "else"),
        S(/^wait (.+) seconds?$/, "wait"),
        S(/^(?:stop all|end)$/, "stop"),
      ],
      looks: [
        S(/^say (.+) for (.+) seconds?$/, "sayFor"),
        S(/^(?:say|write) (.+)$/, "say"),
        S(/^show$/, "show"),
        S(/^hide$/, "hide"),
        S(/^switch backdrop to (.+)$/, "backdrop"),
        S(/^(?:next costume|switch costume to (.+))$/, "costume"),
        S(/^change (?:.+? )?effect by (.+)$/, "effect"),
        S(/^set size to (.+?) ?%$/, "size"),
      ],
      motion: [
        S(/^move (.+) steps?$/, "move"),
        S(/^↻ turn right (.+)$/, "turnRightJr"),
        S(/^(?:turn ↻|↻ turn) (.+) degrees$/, "turnRight"),
        S(/^(?:turn ↺|↺ turn) (.+) degrees$/, "turnLeft"),
        S(/^↱ turn right$/, "turnRight90"),
        S(/^go to x: (.+) y: (.+)$/, "goto"),
        S(/^change x by (.+)$/, "changeX"),
        S(/^change y by (.+)$/, "changeY"),
        S(/^set x to (.+)$/, "setX"),
        S(/^set y to (.+)$/, "setY"),
        S(/^➡ move right (.+?)(?: steps?)?$/, "jrRight"),
        S(/^⬅ move left (.+?)(?: steps?)?$/, "jrLeft"),
        S(/^⬆ forward (.+)$/, "jrUp"),
        S(/^⤴ jump(?: (.+) times)?$/, "jump"),
      ],
      sensing: [S(/^ask (.+?)(?: and wait)?$/, "ask")],
      sound: [
        S(/^(?:start sound|play sound) (.+?)( until done)?$/, "sound"),
        S(/^(?:play the )?(.+?) sound$/, "sound"),
      ],
      variables: [
        S(/^replace item (.+?) of (.+?) with (.+)$/, "replaceItemRu"),
        S(/^set (.+?) to (.+)$/, "setVar"),
        S(/^change (.+?) by (.+)$/, "changeVar"),
        S(/^add (.+) to (\S+)$/, "addToList"),
        S(/^delete all of (.+)$/, "clearList"),
      ],
      pen: [
        S(/^pen down$/, "penDown"),
        S(/^pen up$/, "penUp"),
        S(/^erase all$/, "penClear"),
        S(/^set pen colou?r to (.+)$/, "penColor"),
        S(/^change pen colou?r by (.+)$/, "penColorBy"),
        S(/^set pen size to (.+)$/, "penSize"),
      ],
      event: [
        S(/^broadcast (.+) and wait$/, "broadcastWait"),
        S(/^broadcast (.+)$/, "broadcast"),
      ],
    },
  };

  // Boşlovçi bloklar (hat): [regex, tur]
  const HATS = {
    uz: [
      [/^(.+) ni qabul qilganda$/, "receive"],
      [/^(.+) tugmasi bosilganda$/, "key"],
      [/(çap|ōng|yuqori|past) strelka(?:si)? bosilganda$/, "arrow"],
      [/sprayt bosilganda|qahramonga bosilganda/, "click"],
      [/klon sifatida boşlanganda/, "clone"],
      [/bosilganda$|boşlaş$|bayroq/, "flag"],
    ],
    ru: [
      [/^когда я получу (.+)$/, "receive"],
      [/^когда клавиша (.+) нажата$/, "key"],
      [/при нажатии стрелки (влево|вправо|вверх|вниз)/, "arrow"],
      [/спрайт нажат|на героя/, "click"],
      [/когда я начинаю как клон/, "clone"],
      [/▶|флаж|старт|нажат|при нажатии/, "flag"],
    ],
    en: [
      [/^when I receive (.+)$/i, "receive"],
      [/^when (.+) key pressed$/, "key"],
      [/when the (left|right|up|down) arrow is pressed/, "arrow"],
      [/sprite clicked|character is tapped/, "click"],
      [/when I start as a clone/i, "clone"],
      [/▶|green flag|start|clicked/, "flag"],
    ],
  };
  const DEFINE = {
    uz: (s) => { const m = s.match(/^aniqlaş:? (.+)$/) || s.match(/^(.+) ni aniqlaş$/); return m && m[1]; },
    ru: (s) => { const m = s.match(/^определить (.+)$/); return m && m[1]; },
    en: (s) => { const m = s.match(/^define (.+)$/); return m && m[1]; },
  };

  function keyName(text) {
    const t = keyOf(text);
    if (/yuqori|вверх|^up/.test(t)) return "ArrowUp";
    if (/past|вниз|^down/.test(t)) return "ArrowDown";
    if (/ōng|o'ng|вправо|^right/.test(t)) return "ArrowRight";
    if (/çap|chap|влево|^left/.test(t)) return "ArrowLeft";
    if (/bōş|bo'sh|пробел|space/.test(t)) return " ";
    if (/har qanday|любая|any/.test(t)) return "any";
    return t.slice(0, 1);
  }

  const COLORS = {
    qizil: "#e53935", красный: "#e53935", red: "#e53935",
    yaşil: "#43a047", зелёный: "#43a047", зеленый: "#43a047", green: "#43a047",
    kōk: "#1e88e5", синий: "#1e88e5", blue: "#1e88e5", havorang: "#29b6f6", голубой: "#29b6f6",
    sariq: "#fdd835", жёлтый: "#fdd835", желтый: "#fdd835", yellow: "#fdd835",
    qora: "#222", чёрный: "#222", черный: "#222", black: "#222",
    oq: "#fff", белый: "#fff", white: "#fff",
    binafşa: "#8e24aa", фиолетовый: "#8e24aa", purple: "#8e24aa",
    "tōq sariq": "#fb8c00", оранжевый: "#fb8c00", orange: "#fb8c00", pushti: "#ec407a", розовый: "#ec407a", pink: "#ec407a",
  };

  // ------------------------------------------------------------ dasturni tuziş
  class Block {
    constructor(el) {
      this.el = el;
      this.cat = (el.className.match(/\bsb-(\w+)/) || [, "motion"])[1];
      this.depth = Number(el.dataset.depth || 0);
      const parsed = parseText(el.dataset.src || el.textContent || "");
      this.skel = parsed.skel;
      this.slots = parsed.slots;
      this.children = [];
      this.elseChildren = null;
    }
  }

  function buildTree(blocks) {
    // Çuqurroq (içkariga surilgan) bloklar oldingi blokning içiga kiradi
    const root = [];
    const stack = [{ depth: -1, list: root, owner: null }];
    for (const block of blocks) {
      while (stack.length > 1 && stack[stack.length - 1].depth >= block.depth) stack.pop();
      const top = stack[stack.length - 1];
      const siblings = top.list;
      const prev = siblings[siblings.length - 1];
      if (block.op === "else" && prev && prev.op === "if") {
        prev.elseChildren = [];
        stack.push({ depth: block.depth, list: prev.elseChildren, owner: prev, isElse: true });
        continue;
      }
      siblings.push(block);
      stack.push({ depth: block.depth, list: block.children, owner: block });
    }
    return root;
  }

  // ------------------------------------------------------------ bajaruvçi (runtime)
  class Stop extends Error {}

  class Runtime {
    constructor(box, stage) {
      this.box = box;
      this.stage = stage;
      this.lang = WORDS[LANG] ? LANG : "uz";
      this.vars = new Map();
      this.lists = new Map();
      this.answer = "";
      this.keys = new Set();
      this.stopped = false;
      this.started = performance.now();
      this.sprite = { x: 0, y: 0, dir: 90, visible: true, size: 100, hue: 0, pen: false, penColor: "#4c97ff", penSize: 2 };
      this.mouse = { x: -999, y: -999 };
      this.procs = new Map();
      this.receivers = [];
      this.keyScripts = [];
      this.clickScripts = [];
      this.warned = new Set();
      this.running = 0;
    }

    // ---- qiymat qidiruvi
    lookup(name, ctx) {
      const raw = name.trim();
      const key = keyOf(raw);
      if (ctx && ctx.params && ctx.params.has(key)) return ctx.params.get(key);
      if (this.vars.has(key)) return this.vars.get(key);
      if (this.lists.has(key)) return toStr(this.lists.get(key));
      if (WORDS[this.lang].answer.includes(key)) return this.answer;
      if (WORDS[this.lang].empty.includes(key)) return "";
      return raw;
    }
    listOf(text, ev) {
      const m = text.trim().match(/^⟦(\d+)⟧$/);
      const name = keyOf(m ? toStr(ev(text)) : text);
      if (!this.lists.has(name)) {
        if (this.vars.has(name)) return [...toStr(this.vars.get(name))];
        this.lists.set(name, []);
        this.monitor();
      }
      return this.lists.get(name);
    }
    item(listText, index) {
      const name = keyOf(listText);
      const value = this.lists.get(name);
      const seq = value || [...toStr(this.vars.get(name) ?? "")];
      const i = Math.round(toNum(index));
      return i >= 1 && i <= seq.length ? seq[i - 1] : "";
    }
    lengthOf(text, ev) {
      const name = keyOf(text);
      if (this.lists.has(name)) return this.lists.get(name).length;
      return toStr(ev(text)).length;
    }
    contains(text, value, ev) {
      const name = keyOf(text);
      if (this.lists.has(name)) return this.lists.get(name).some((x) => compare(x, value) === 0);
      return toStr(ev(text)).toLowerCase().includes(toStr(value).toLowerCase());
    }
    indexOf(text, value) {
      const list = this.lists.get(keyOf(text)) || [];
      return list.findIndex((x) => compare(x, value) === 0) + 1;
    }
    touching(name, ev) {
      const t = keyOf(toStr(/⟦/.test(name) ? ev(name) : name));
      if (/kōrsatkiç|указател|mouse/.test(t)) return this.mouseOnSprite();
      if (/çet|край|edge/.test(t)) return Math.abs(this.sprite.x) >= 230 || Math.abs(this.sprite.y) >= 170;
      return false; // sahnada boşqa sprayt yōq
    }
    keyDown(name, ev) {
      const k = keyName(toStr(/⟦/.test(name) ? ev(name) : name));
      return k === "any" ? this.keys.size > 0 : this.keys.has(k);
    }
    mouseOnSprite() {
      return Math.abs(this.mouse.x - this.sprite.x) < 30 && Math.abs(this.mouse.y - this.sprite.y) < 30;
    }
    timer() { return Number(((performance.now() - this.started) / 1000).toFixed(2)); }

    // ---- ifodani hisoblaş
    evaluate(skel, slots, ctx, boolean = false) {
      const ev = (s, b = false) => this.evaluate(s, slots, ctx, b);
      const s = skel.trim();
      if (!s) return "";
      const only = s.match(/^⟦(\d+)⟧$/);
      if (only) {
        const slot = slots[Number(only[1])];
        if (!slot) return "";
        if (slot.k === "grp") return this.evaluate(slot.skel, slot.slots, ctx, boolean);
        return slot.v;
      }
      const W = WORDS[this.lang];
      const join = JOIN[this.lang](s);
      if (join) return join.map((part) => toStr(ev(part))).join("");
      // “(`Qadam` va i) de” — “ni birlaştiriş” yozilmasa ham, matn qatnaşgani uçun bu birlaştiriş
      if (!boolean) {
        const parts = s.split(W.and);
        const isText = (part) => { const m = part.trim().match(/^⟦(\d+)⟧$/); return m && slots[Number(m[1])]?.k === "lit" && !isNum(slots[Number(m[1])].v); };
        if (parts.length > 1 && parts.some(isText)) return parts.map((part) => toStr(ev(part))).join("");
      }
      const looksLogical = (part) => /⟦|[=<>≠]/.test(part) || boolean;
      for (const [word, fn] of [[W.or, "some"], [W.and, "every"]]) {
        const parts = s.split(word);
        if (parts.length > 1 && parts.every(looksLogical)) return parts[fn]((part) => truthy(ev(part, true)));
      }
      // Scratch’dagi olti burçakli mantiqiy blok: < ball > 59 > — taşqi < > qavs vazifasida
      const hex = s.match(/^<\s+(.+)\s+>$/);
      if (hex) return truthy(ev(hex[1], true));
      const not = s.match(NOT[this.lang]);
      if (not) return !truthy(ev(not[1], true));
      const cmp = s.match(/^(.+?)\s*(=|≠|<=|>=|≤|≥|<|>)\s*(.+)$/);
      if (cmp) {
        const d = compare(ev(cmp[1]), ev(cmp[3]));
        return { "=": d === 0, "≠": d !== 0, "<": d < 0, ">": d > 0, "<=": d <= 0, "≤": d <= 0, ">=": d >= 0, "≥": d >= 0 }[cmp[2]];
      }
      let m = s.match(/^(.+)\s([+-])\s(.+?)$/);
      if (m && !/^\s*$/.test(m[1])) return m[2] === "+" ? toNum(ev(m[1])) + toNum(ev(m[3])) : toNum(ev(m[1])) - toNum(ev(m[3]));
      m = s.match(/^(.+)\s(\*|\/|mod|%)\s(.+?)$/);
      if (m) {
        const a = toNum(ev(m[1]));
        const b = toNum(ev(m[3]));
        if (m[2] === "*") return a * b;
        if (m[2] === "/") return b === 0 ? (a === 0 ? NaN : a > 0 ? Infinity : -Infinity) : a / b;
        return b === 0 ? NaN : ((a % b) + b) % b;
      }
      for (const [pattern, fn] of REPORTERS[this.lang]) {
        const r = s.match(pattern);
        if (r) return fn(r, ev, this, ctx);
      }
      if (isNum(s)) return Number(s);
      return this.lookup(s, ctx);
    }

    // ---- sahna yordamçilari
    frame() {
      return new Promise((resolve) => requestAnimationFrame(() => resolve()));
    }
    async sleep(seconds) {
      const end = performance.now() + Math.min(Math.max(seconds, 0), 10) * 1000;
      while (performance.now() < end) {
        this.check();
        await this.frame();
      }
    }
    check() {
      if (this.stopped) throw new Stop();
    }
    log(text, kind = "") { this.stage.log(text, kind); }
    warn(block) {
      block.el.classList.add("sb-skip");
      if (this.warned.has(block)) return;
      this.warned.add(block);
      this.log(`${ST.skipped}${block.el.textContent.trim()}`, "info");
    }
    monitor() { this.stage.monitors(this.vars, this.lists); }

    async glide(dx, dy, ms) {
      const sp = this.sprite;
      const steps = Math.max(1, Math.round(ms / 16));
      const sx = sp.x;
      const sy = sp.y;
      for (let i = 1; i <= steps; i += 1) {
        this.check();
        const nx = Math.max(-240, Math.min(240, sx + (dx * i) / steps));
        const ny = Math.max(-180, Math.min(180, sy + (dy * i) / steps));
        if (sp.pen) this.stage.line(sp.x, sp.y, nx, ny, sp.penColor, sp.penSize);
        sp.x = nx;
        sp.y = ny;
        this.stage.draw(sp);
        if (steps > 1) await this.frame();
      }
    }

    // ---- bloklarni bajariş
    async run(list, ctx) {
      for (const block of list) {
        this.check();
        await this.exec(block, ctx);
      }
    }

    // Haqiqiy Scratch kabi: sikl faqat sahnada nimadir ōzgarganda (yoki 50 ms ōtganda) kadr kutadi
    async loopTick() {
      this.check();
      const now = performance.now();
      if (this.stage.dirty || now - (this.lastYield || 0) > 50) {
        this.stage.dirty = false;
        this.lastYield = now;
        await this.frame();
      }
    }

    async exec(block, ctx) {
      const el = block.el;
      el.classList.add("sb-active");
      clearTimeout(el._yd);
      el._yd = setTimeout(() => el.classList.remove("sb-active"), 260);
      const ev = (s, b = false) => this.evaluate(s, block.slots, ctx, b);
      const a = block.args || [];
      const sp = this.sprite;
      const inner = { ...ctx, loop: true };
      const anim = (ms) => (ctx.loop ? 0 : ms); // sikl içida harakat darhol, taşqarida silliq
      const turned = async () => { this.stage.draw(sp); if (!ctx.loop) await this.frame(); };
      switch (block.op) {
        case "repeat": {
          const n = Math.max(0, Math.round(toNum(ev(a[0]))));
          for (let i = 0; i < n; i += 1) { await this.run(block.children, inner); await this.loopTick(); }
          break;
        }
        case "forever":
          for (;;) { await this.run(block.children, inner); await this.loopTick(); }
        case "until":
          while (!truthy(ev(a[0], true))) { await this.run(block.children, inner); await this.loopTick(); }
          break;
        case "if":
          if (truthy(ev(a[0], true))) await this.run(block.children, ctx);
          else if (block.elseChildren) await this.run(block.elseChildren, ctx);
          break;
        case "else":
          await this.run(block.children, ctx);
          break;
        case "wait": await this.sleep(toNum(ev(a[0]))); break;
        case "stop": this.stopAll(); this.finish(ST.done); throw new Stop();
        case "say": this.say(toStr(ev(a[0]))); break;
        case "sayFor": {
          this.say(toStr(ev(a[0])));
          await this.sleep(toNum(ev(a[1])));
          this.stage.bubble("");
          break;
        }
        case "show": sp.visible = true; this.stage.draw(sp); break;
        case "hide": sp.visible = false; this.stage.draw(sp); break;
        case "backdrop": this.stage.backdrop(toStr(ev(a[0]))); break;
        case "costume": this.stage.wiggle(); break;
        case "effect": sp.hue += toNum(ev(a[0])); this.stage.draw(sp); break;
        case "size": sp.size = Math.max(5, Math.min(300, toNum(ev(a[0])))); this.stage.draw(sp); break;
        case "move": {
          const n = toNum(ev(a[0]));
          const rad = (sp.dir * Math.PI) / 180;
          await this.glide(n * Math.sin(rad), n * Math.cos(rad), anim(Math.min(Math.abs(n) * 3, 220)));
          break;
        }
        case "turnRight": sp.dir = norm180(sp.dir + toNum(ev(a[0]))); await turned(); break;
        case "turnLeft": sp.dir = norm180(sp.dir - toNum(ev(a[0]))); await turned(); break;
        case "turnRight90": sp.dir = norm180(sp.dir + 90); this.stage.draw(sp); await this.sleep(0.15); break;
        case "turnRightJr": sp.dir = norm180(sp.dir + 30 * toNum(ev(a[0]))); this.stage.draw(sp); await this.sleep(0.15); break;
        case "goto": await this.glide(toNum(ev(a[0])) - sp.x, toNum(ev(a[1])) - sp.y, anim(120)); break;
        case "changeX": await this.glide(toNum(ev(a[0])), 0, anim(60)); break;
        case "changeY": await this.glide(0, toNum(ev(a[0])), anim(60)); break;
        case "setX": await this.glide(toNum(ev(a[0])) - sp.x, 0, anim(60)); break;
        case "setY": await this.glide(0, toNum(ev(a[0])) - sp.y, anim(60)); break;
        case "jrRight": await this.glide(20 * toNum(ev(a[0])), 0, 300); break;
        case "jrLeft": await this.glide(-20 * toNum(ev(a[0])), 0, 300); break;
        case "jrUp": await this.glide(0, 20 * toNum(ev(a[0])), 300); break;
        case "jump": {
          const n = a[0] ? Math.max(1, Math.round(toNum(ev(a[0])))) : 1;
          for (let i = 0; i < n; i += 1) { await this.glide(0, 40, 160); await this.glide(0, -40, 160); }
          break;
        }
        case "ask": {
          const question = toStr(ev(a[0]));
          this.say(question, "❓");
          this.answer = await this.stage.ask(() => this.check());
          this.log(`👤 ${this.answer}`, "you");
          this.stage.bubble("");
          break;
        }
        case "sound": {
          const name = toStr(ev(a[0])) || "pop";
          this.log(`🔊 ${name}`, "info");
          this.stage.beep(name);
          await this.sleep(a[1] ? 0.4 : 0.05);
          break;
        }
        case "setVar": this.vars.set(this.nameOf(a[0], block), ev(a[1])); this.monitor(); break;
        case "changeVar": {
          const key = this.nameOf(a[0], block);
          this.vars.set(key, toNum(this.vars.get(key)) + toNum(ev(a[1])));
          this.monitor();
          break;
        }
        case "addToList": this.listOf(a[1], ev).push(ev(a[0])); this.monitor(); break;
        case "clearList": this.listOf(a[0], ev).length = 0; this.monitor(); break;
        case "replaceItem": case "replaceItemRu": {
          const [listText, indexText, valueText] = block.op === "replaceItem" ? a : [a[1], a[0], a[2]];
          const list = this.listOf(listText, ev);
          const i = Math.round(toNum(ev(indexText)));
          if (i >= 1 && i <= list.length) list[i - 1] = ev(valueText);
          this.monitor();
          break;
        }
        case "penDown": sp.pen = true; this.stage.line(sp.x, sp.y, sp.x, sp.y, sp.penColor, sp.penSize); break;
        case "penUp": sp.pen = false; break;
        case "penClear": this.stage.clearPen(); break;
        case "penColor": {
          const value = ev(a[0]);
          sp.penColor = colorOf(value);
          if (isNum(value)) sp.penHue = toNum(value);
          break;
        }
        case "penColorBy":
          sp.penHue = (sp.penHue ?? 60) + toNum(ev(a[0]));
          sp.penColor = `hsl(${((sp.penHue * 3.6) % 360 + 360) % 360} 80% 50%)`;
          break;
        case "penSize": sp.penSize = Math.max(1, toNum(ev(a[0]))); break;
        case "broadcast": this.broadcast(toStr(ev(a[0]))); break;
        case "broadcastWait": await Promise.all(this.broadcast(toStr(ev(a[0])))); break;
        case "call": {
          const proc = block.proc;
          const params = new Map(proc.params.map((p, i) => [p, ev(block.callArgs[i] || "")]));
          await this.run(proc.body, { params });
          break;
        }
        case "define": case "hat": break;
        default: this.warn(block);
      }
    }

    nameOf(text, block) {
      const m = text.trim().match(/^⟦(\d+)⟧$/);
      const slot = m && block.slots[Number(m[1])];
      return keyOf(slot ? (slot.k === "grp" ? slot.raw : slot.v) : text);
    }

    say(text, icon = "💬") {
      this.stage.bubble(text);
      if (text) this.log(`${icon} ${text}`);
    }

    broadcast(name) {
      const key = keyOf(name);
      return this.receivers.filter((r) => r.name === key).map((r) => this.start(r.body));
    }

    start(body) {
      this.running += 1;
      this.stage.busy(true);
      return this.run(body, {}).catch((error) => {
        if (!(error instanceof Stop)) this.log(`${ST.error}${error.message}`, "err");
      }).finally(() => {
        this.running -= 1;
        this.idle();
      });
    }

    idle() {
      if (this.running || this.stopped) return;
      if (this.keyScripts.length || this.clickScripts.length) {
        if (!this.waitingShown) { this.waitingShown = true; this.log(ST.waiting, "info"); }
      } else {
        this.finish(ST.done);
      }
    }

    stopAll() {
      if (this.stopped) return;
      this.stopped = true;
      this.stage.ask.cancel?.();
    }

    finish(message) {
      if (this.finished) return;
      this.finished = true;
      this.stopped = true;
      clearTimeout(this.guard);
      this.log(message, "info");
      this.stage.busy(false);
      this.onFinish?.();
    }
  }

  function norm180(d) {
    let x = ((d + 180) % 360 + 360) % 360 - 180;
    if (x === -180) x = 180;
    return x;
  }
  function colorOf(value) {
    if (isNum(value)) return `hsl(${(toNum(value) * 3.6) % 360} 80% 50%)`;
    const t = keyOf(value);
    if (COLORS[t]) return COLORS[t];
    const probe = new Option().style;
    probe.color = t;
    return probe.color ? t : "#4c97ff";
  }

  // ------------------------------------------------------------ bloklarni tayyorlaş
  function compile(box, rt) {
    const lang = rt.lang;
    const blocks = [...box.querySelectorAll(".scratch-stack .sb")].map((el) => new Block(el));
    for (const b of blocks) {
      b.el.classList.remove("sb-skip");
      const hat = b.cat === "event" || b.cat === "control" ? HATS[lang].find(([re]) => re.test(b.skel)) : null;
      const def = b.cat === "myblocks" ? DEFINE[lang](b.skel) : null;
      if (hat && !(b.cat === "control" && hat[1] !== "clone")) {
        b.op = "hat";
        b.hat = hat[1];
        const m = b.skel.match(hat[0]);
        b.hatArg = m && m[1] ? m[1] : "";
        continue;
      }
      if (def) {
        b.op = "define";
        b.defSkel = def;
        continue;
      }
      const table = (STATEMENTS[lang][b.cat] || []);
      let found = null;
      for (const [re, op] of table) {
        const m = b.skel.match(re);
        if (m) { found = op; b.args = m.slice(1).map((x) => x || ""); break; }
      }
      if (!found && /^⟦\d+⟧$/.test(b.skel) && (b.cat === "looks" || b.cat === "sound")) {
        found = b.cat === "looks" ? "say" : "sound";
        b.args = [b.skel];
      }
      b.op = found || "unknown";
    }
    // Tuzilma: içkariga surilgan bloklar
    const tree = buildTree(blocks);
    // Ōz bloklari (myblocks): ta’riflar
    const signature = (skel) => skel.replace(/⟦\d+⟧/g, "%").replace(/\s+/g, " ").trim().toLowerCase();
    const scripts = [];
    let current = null;
    for (const b of tree) {
      if (b.op === "hat" || b.op === "define") {
        current = { head: b, body: [...b.children] };
        scripts.push(current);
      } else if (current) {
        current.body.push(b);
      } else {
        current = { head: null, body: [b] };
        scripts.push(current);
      }
    }
    for (const s of scripts) {
      if (s.head && s.head.op === "define") {
        const parsed = parseText(s.head.el.dataset.src);
        const defSkel = DEFINE[lang](parsed.skel);
        const params = [];
        const sig = signature(defSkel.replace(/⟦(\d+)⟧/g, (_, i) => {
          const slot = parsed.slots[Number(i)];
          params.push(keyOf(slot ? (slot.raw ?? slot.v) : ""));
          return "⟦0⟧";
        }));
        rt.procs.set(sig, { params, body: s.body });
      }
    }
    // Çaqiriqlarni topiş (har qanday kategoriyada noma’lum qolgan blok)
    const linkCalls = (list) => list.forEach((b) => {
      if (b.op === "unknown" || (b.cat === "myblocks" && b.op !== "define")) {
        const sig = signature(b.skel);
        const proc = rt.procs.get(sig);
        if (proc) {
          b.op = "call";
          b.proc = proc;
          b.callArgs = (b.skel.match(/⟦\d+⟧/g) || []);
        }
      }
      linkCalls(b.children);
      if (b.elseChildren) linkCalls(b.elseChildren);
    });
    linkCalls(tree);
    scripts.forEach((s) => linkCalls(s.body));
    return scripts;
  }

  // ------------------------------------------------------------ sahna (Stage)
  function createStage(box) {
    const wrap = box.querySelector("[data-stage-wrap]");
    wrap.innerHTML = `
      <div class="stage" tabindex="0" aria-label="Scratch">
        <div class="stage-bg"></div>
        <canvas class="stage-pen" width="480" height="360"></canvas>
        <div class="stage-backdrop-name"></div>
        <div class="stage-monitors"></div>
        <div class="stage-sprite" aria-hidden="true"><span>🐱</span></div>
        <div class="stage-bubble" hidden></div>
        <form class="stage-ask" hidden><input type="text" autocomplete="off" aria-label="${ST.answer}"><button type="submit" class="btn btn-run">✓</button></form>
      </div>
      <div class="stage-log" aria-live="polite"><div class="stage-log-title">${ST.log}</div></div>`;
    const stage = wrap.querySelector(".stage");
    const pen = wrap.querySelector(".stage-pen").getContext("2d");
    const spriteEl = wrap.querySelector(".stage-sprite");
    const bubbleEl = wrap.querySelector(".stage-bubble");
    const askForm = wrap.querySelector(".stage-ask");
    const askInput = askForm.querySelector("input");
    const logEl = wrap.querySelector(".stage-log");
    const monitorsEl = wrap.querySelector(".stage-monitors");
    const bgEl = wrap.querySelector(".stage-bg");
    const backdropName = wrap.querySelector(".stage-backdrop-name");
    let audio = null;
    const pos = (x, y) => [`${((x + 240) / 480) * 100}%`, `${((180 - y) / 360) * 100}%`];

    const api = {
      el: stage,
      dirty: false,
      draw(sp) {
        api.dirty = true;
        const [left, top] = pos(sp.x, sp.y);
        spriteEl.style.left = left;
        spriteEl.style.top = top;
        spriteEl.style.transform = `translate(-50%, -50%) rotate(${sp.dir - 90}deg) scale(${sp.size / 100})`;
        spriteEl.style.filter = sp.hue ? `hue-rotate(${(sp.hue * 3.6) % 360}deg)` : "";
        spriteEl.hidden = !sp.visible;
        bubbleEl.style.left = left;
        bubbleEl.style.top = top;
      },
      bubble(text) {
        api.dirty = true;
        bubbleEl.hidden = !text;
        bubbleEl.textContent = text;
      },
      line(x1, y1, x2, y2, color, size) {
        api.dirty = true;
        pen.strokeStyle = color;
        pen.lineWidth = size;
        pen.lineCap = "round";
        pen.beginPath();
        pen.moveTo(x1 + 240, 180 - y1);
        pen.lineTo(x2 + 240, 180 - y2);
        pen.stroke();
      },
      clearPen() { pen.clearRect(0, 0, 480, 360); },
      backdrop(name) {
        let h = 0;
        for (const ch of name) h = (h * 31 + ch.codePointAt(0)) % 360;
        bgEl.style.background = `linear-gradient(180deg, hsl(${h} 70% 88%), hsl(${(h + 40) % 360} 60% 75%))`;
        backdropName.textContent = `🖼 ${name}`;
      },
      wiggle() {
        spriteEl.classList.remove("wiggle");
        void spriteEl.offsetWidth;
        spriteEl.classList.add("wiggle");
      },
      log(text, kind) {
        const row = document.createElement("div");
        row.className = `stage-log-row ${kind || ""}`;
        row.textContent = text;
        logEl.append(row);
        logEl.scrollTop = logEl.scrollHeight;
      },
      monitors(vars, lists) {
        monitorsEl.textContent = "";
        const add = (name, value) => {
          const row = document.createElement("div");
          row.className = "stage-monitor";
          const label = document.createElement("span");
          label.textContent = name;
          const val = document.createElement("b");
          val.textContent = value;
          row.append(label, val);
          monitorsEl.append(row);
        };
        vars.forEach((v, k) => add(k, toStr(v)));
        lists.forEach((v, k) => add(k, `[${v.map(toStr).join(", ")}]`));
      },
      ask(check) {
        askForm.hidden = false;
        askInput.value = "";
        askInput.focus({ preventScroll: true });
        return new Promise((resolve, reject) => {
          const timer = setInterval(() => { try { check(); } catch (e) { done(); reject(e); } }, 100);
          const done = () => {
            clearInterval(timer);
            askForm.hidden = true;
            askForm.onsubmit = null;
            api.ask.cancel = null;
          };
          askForm.onsubmit = (event) => {
            event.preventDefault();
            const value = askInput.value;
            done();
            stage.focus({ preventScroll: true });
            resolve(value);
          };
          api.ask.cancel = () => { done(); reject(new Stop()); };
        });
      },
      beep(name) {
        try {
          audio ||= new (window.AudioContext || window.webkitAudioContext)();
          let h = 0;
          for (const ch of name) h = (h * 17 + ch.codePointAt(0)) % 600;
          const osc = audio.createOscillator();
          const gain = audio.createGain();
          osc.frequency.value = 300 + h;
          gain.gain.setValueAtTime(0.12, audio.currentTime);
          gain.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 0.25);
          osc.connect(gain).connect(audio.destination);
          osc.start();
          osc.stop(audio.currentTime + 0.25);
        } catch { /* tovuş yōq */ }
      },
      busy(on) { stage.classList.toggle("is-running", on); },
      reset() {
        api.clearPen();
        api.bubble("");
        askForm.hidden = true;
        logEl.querySelectorAll(".stage-log-row").forEach((r) => r.remove());
        monitorsEl.textContent = "";
        bgEl.style.background = "";
        backdropName.textContent = "";
      },
      spriteEl,
    };
    return api;
  }

  // ------------------------------------------------------------ tugmalar
  scratchBoxes.forEach((box) => {
    const runButton = box.querySelector("[data-scratch-run]");
    const stopButton = box.querySelector("[data-scratch-stop]");
    const wrap = box.querySelector("[data-stage-wrap]");
    let stage = null;
    let rt = null;
    let listeners = [];

    const detach = () => { listeners.forEach(([t, e, f]) => t.removeEventListener(e, f)); listeners = []; };
    const on = (target, event, fn) => { target.addEventListener(event, fn); listeners.push([target, event, fn]); };

    const stop = (message) => {
      if (!rt) return;
      rt.stopAll();
      rt.finish(message || ST.stopped);
    };

    stopButton.addEventListener("click", () => stop(ST.stopped));

    runButton.addEventListener("click", () => {
      if (rt) { const old = rt; old.onFinish = null; stop(ST.stopped); }
      detach();
      wrap.hidden = false;
      stage ||= createStage(box);
      stage.reset();
      rt = new Runtime(box, stage);
      const current = rt;
      stage.draw(rt.sprite);
      stopButton.hidden = false;
      current.onFinish = () => { stopButton.hidden = true; detach(); };

      let scripts;
      try {
        scripts = compile(box, current);
      } catch (error) {
        stage.log(`${ST.error}${error.message}`, "err");
        return;
      }
      const flag = scripts.filter((s) => !s.head || s.head.hat === "flag");
      current.receivers = scripts.filter((s) => s.head && s.head.hat === "receive")
        .map((s) => ({ name: keyOf(stripArg(s.head)), body: s.body }));
      current.keyScripts = scripts.filter((s) => s.head && (s.head.hat === "key" || s.head.hat === "arrow"))
        .map((s) => ({ key: keyName(stripArg(s.head)), body: s.body }));
      current.clickScripts = scripts.filter((s) => s.head && s.head.hat === "click").map((s) => s.body);
      scripts.filter((s) => s.head && s.head.hat === "clone").forEach((s) => current.warn(s.head));

      on(stage.el, "keydown", (event) => {
        const key = event.key.length === 1 ? event.key.toLowerCase() : event.key;
        if (/^Arrow| /.test(event.key)) event.preventDefault();
        if (current.keys.has(key)) return;
        current.keys.add(key);
        current.keyScripts.filter((k) => k.key === key || k.key === "any").forEach((k) => current.start(k.body));
      });
      on(stage.el, "keyup", (event) => current.keys.delete(event.key.length === 1 ? event.key.toLowerCase() : event.key));
      on(stage.el, "pointermove", (event) => {
        const r = stage.el.getBoundingClientRect();
        current.mouse = { x: ((event.clientX - r.left) / r.width) * 480 - 240, y: 180 - ((event.clientY - r.top) / r.height) * 360 };
      });
      on(stage.spriteEl, "click", () => current.clickScripts.forEach((body) => current.start(body)));

      current.guard = setTimeout(() => { current.stopAll(); current.finish(ST.timeout); }, 120000);
      stage.el.focus({ preventScroll: true });
      if (!flag.length && !current.keyScripts.length && !current.clickScripts.length) {
        current.finish(ST.noScript);
        return;
      }
      if (!flag.length) { current.idle(); return; }
      flag.forEach((s) => current.start(s.body));
    });
  });

  function stripArg(head) {
    const text = head.hatArg || head.skel;
    const m = text.match(/⟦(\d+)⟧/);
    if (m) {
      const slot = head.slots[Number(m[1])];
      return slot ? (slot.v ?? slot.raw) : text;
    }
    return text.replace(/^when (the )?|^когда /i, "");
  }
})();
