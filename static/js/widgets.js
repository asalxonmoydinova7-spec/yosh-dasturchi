/* Yoş dasturçi — darslar içidagi interaktiv animatsiyalar (uz / ru / en).
 * Markdown'da:  ::: widget nomi
 */
(() => {
  "use strict";

  const LANG = (window.YD && window.YD.lang) || document.documentElement.lang || "uz";
  const L = (uz, ru, en) => ({ uz, ru, en })[LANG] ?? uz;
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, reducedMotion ? Math.min(ms, 40) : ms));
  const esc = (value) => String(value).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));
  const pyRepr = (value) => (typeof value === "string" ? `'${value}'` : typeof value === "boolean" ? (value ? "True" : "False") : String(value));
  const UI = {
    kicker: L("Interaktiv animatsiya", "Интерактивная анимация", "Interactive animation"),
    run: L("▶ Işga tuşiriş", "▶ Запустить", "▶ Run"),
    memory: L("Xotira", "Память", "Memory"),
    screen: L("Ekran", "Экран", "Screen"),
    empty: L("hali bōş", "пока пусто", "empty for now"),
    next: L("Keyingi qadam ▶", "Следующий шаг ▶", "Next step ▶"),
    restart: L("↺ Boşidan", "↺ Сначала", "↺ Restart"),
  };

  function frame(root, icon, title, hint) {
    root.innerHTML = `
      <div class="widget-head"><span class="widget-icon" aria-hidden="true">${icon}</span>
        <div><span class="widget-kicker">${UI.kicker}</span><strong>${title}</strong></div></div>
      ${hint ? `<p class="widget-hint">${hint}</p>` : ""}
      <div class="widget-body"></div>`;
    return root.querySelector(".widget-body");
  }
  function codeLines(lines) {
    return `<pre class="w-code">${lines.map((text, i) => `<span class="w-line" data-line="${i}"><span class="w-ln">${i + 1}</span>${esc(text) || " "}</span>`).join("")}</pre>`;
  }
  function setLine(container, index, text) {
    container.querySelector(`[data-line="${index}"]`).lastChild.textContent = text;
  }
  function highlightLine(container, index) {
    container.querySelectorAll(".w-line").forEach((line) => line.classList.toggle("active", Number(line.dataset.line) === index));
  }
  function flash(node, cls = "flash") {
    node.classList.remove(cls);
    void node.offsetWidth;
    node.classList.add(cls);
  }
  function runner() {
    let id = 0;
    return { start: () => ++id, alive: (myId) => myId === id, stop: () => { id += 1; } };
  }

  const WIDGETS = {};

  // ================================================================ algoritm tartibi
  WIDGETS["algorithm-order"] = (root) => {
    const body = frame(root, "🍵", L("Çoy damlaş algoritmi", "Алгоритм заваривания чая", "Tea-making algorithm"),
      L("Qadamlarni ↑ ↓ tugmalari bilan tōḡri tartibga keltiring va tekşiring.", "Расставьте шаги по порядку кнопками ↑ ↓ и проверьте.", "Put the steps in order with the ↑ ↓ buttons and check."));
    const correct = [
      ["🫖", L("Çoynakka suv quyiş", "Налить воду в чайник", "Pour water into the kettle")],
      ["🔥", L("Suvni qaynatiş", "Вскипятить воду", "Boil the water")],
      ["🌿", L("Çoynakka çoy soliş", "Положить заварку в чайник", "Put tea leaves in the teapot")],
      ["💧", L("Qaynagan suvni çoyga quyiş", "Залить заварку кипятком", "Pour boiling water over the tea")],
      ["⏳", L("5 daqiqa damlab qōyiş", "Подождать 5 минут", "Let it brew for 5 minutes")],
      ["🍵", L("Piyolaga quyib, içiş", "Налить в чашку и пить", "Pour into a cup and drink")],
    ];
    let order = [3, 0, 5, 2, 4, 1];
    body.innerHTML = `<ol class="order-list"></ol>
      <div class="w-actions"><button class="btn btn-primary" data-check>✓ ${L("Tekşiriş", "Проверить", "Check")}</button><button class="btn btn-soft" data-shuffle>🔀 ${L("Aralaştiriş", "Перемешать", "Shuffle")}</button></div>
      <p class="w-message" aria-live="polite"></p><div class="order-stage" aria-hidden="true"></div>`;
    const list = body.querySelector(".order-list");
    const message = body.querySelector(".w-message");
    const stage = body.querySelector(".order-stage");
    function render(moved) {
      list.innerHTML = order.map((stepIndex, position) => `
        <li class="order-item${moved === position ? " moved" : ""}">
          <span class="order-num">${position + 1}</span><span class="order-emoji">${correct[stepIndex][0]}</span>
          <span class="order-text">${correct[stepIndex][1]}</span>
          <span class="order-buttons"><button type="button" aria-label="↑" data-up="${position}" ${position === 0 ? "disabled" : ""}>↑</button>
          <button type="button" aria-label="↓" data-down="${position}" ${position === order.length - 1 ? "disabled" : ""}>↓</button></span></li>`).join("");
    }
    list.addEventListener("click", (event) => {
      const up = event.target.closest("[data-up]");
      const down = event.target.closest("[data-down]");
      if (!up && !down) return;
      const from = Number((up || down).dataset[up ? "up" : "down"]);
      const to = from + (up ? -1 : 1);
      [order[from], order[to]] = [order[to], order[from]];
      message.textContent = "";
      render(to);
      list.querySelector(`[data-${up ? "up" : "down"}="${to}"]`)?.focus();
    });
    body.querySelector("[data-shuffle]").addEventListener("click", () => {
      order = order.map((value) => [Math.random(), value]).sort((a, b) => a[0] - b[0]).map((pair) => pair[1]);
      stage.textContent = "";
      message.textContent = "";
      render();
    });
    body.querySelector("[data-check]").addEventListener("click", async () => {
      const items = [...list.children];
      let allRight = true;
      order.forEach((stepIndex, position) => {
        const right = stepIndex === position;
        allRight &&= right;
        items[position].classList.toggle("right", right);
        items[position].classList.toggle("wrong", !right);
      });
      if (!allRight) {
        message.className = "w-message error";
        message.textContent = L("Qizil qadamlar ōz joyida emas. Kompyuter buyruqlarni aynan siz yozgan tartibda bajaradi!",
          "Красные шаги стоят не на своих местах. Компьютер выполняет команды ровно в том порядке, в каком вы их написали!",
          "The red steps are out of place. A computer runs commands in exactly the order you write them!");
        return;
      }
      message.className = "w-message success";
      message.textContent = L("Barakalla! Bu — algoritm: aniq tartibdagi qadamlar ketma-ketligi.",
        "Молодец! Это и есть алгоритм — последовательность шагов в точном порядке.", "Well done! That is an algorithm: a sequence of steps in an exact order.");
      stage.textContent = "";
      for (const [emoji] of correct) {
        const token = document.createElement("span");
        token.textContent = emoji;
        stage.append(token);
        await sleep(350);
      }
    });
    render();
  };

  // ================================================================ blok-sxema (juft/toq)
  WIDGETS.flowchart = (root) => {
    const even = L("Juft son", "Чётное число", "Even number");
    const odd = L("Toq son", "Нечётное число", "Odd number");
    const body = frame(root, "🔀", L("Blok-sxema: son juftmi yoki toqmi?", "Блок-схема: число чётное или нечётное?", "Flowchart: is the number even or odd?"),
      L("Son kiriting va “Bajariş”ni bosing — algoritm qaysi yōldan yurişini kuzating.", "Введите число и нажмите «Выполнить» — посмотрите, по какому пути пойдёт алгоритм.", "Enter a number and press “Go” — watch which path the algorithm takes."));
    body.innerHTML = `
      <div class="w-controls"><label>${L("Son", "Число", "Number")}: <input type="number" value="7" min="-999" max="999" data-n></label>
        <button class="btn btn-primary" data-go>▶ ${L("Bajariş", "Выполнить", "Go")}</button></div>
      <div class="flow">
        <div class="flow-node oval" data-node="start">${L("Boşlaş", "Начало", "Start")}</div>
        <div class="flow-arrow"></div>
        <div class="flow-node para" data-node="input">${L("n ni kiritiş", "Ввести n", "Input n")}: <b data-show-n>?</b></div>
        <div class="flow-arrow"></div>
        <div class="flow-node diamond" data-node="check"><span>n % 2 == 0 ?</span></div>
        <div class="flow-branches">
          <div class="flow-branch"><span class="flow-label yes">${L("Ha", "Да", "Yes")} (True)</span><div class="flow-arrow"></div><div class="flow-node para" data-node="yes">“${even}”</div></div>
          <div class="flow-branch"><span class="flow-label no">${L("Yōq", "Нет", "No")} (False)</span><div class="flow-arrow"></div><div class="flow-node para" data-node="no">“${odd}”</div></div>
        </div>
        <div class="flow-arrow"></div>
        <div class="flow-node oval" data-node="end">${L("Tugaş", "Конец", "End")}</div>
      </div>
      <p class="w-message" aria-live="polite"></p>`;
    const run = runner();
    const nodes = Object.fromEntries([...body.querySelectorAll("[data-node]")].map((node) => [node.dataset.node, node]));
    const message = body.querySelector(".w-message");
    body.querySelector("[data-go]").addEventListener("click", async () => {
      const myRun = run.start();
      const n = Math.trunc(Number(body.querySelector("[data-n]").value) || 0);
      Object.values(nodes).forEach((node) => node.classList.remove("active", "visited", "skipped"));
      message.textContent = "";
      const isEven = n % 2 === 0;
      const path = ["start", "input", "check", isEven ? "yes" : "no", "end"];
      nodes[isEven ? "no" : "yes"].classList.add("skipped");
      for (const key of path) {
        if (!run.alive(myRun)) return;
        Object.values(nodes).forEach((node) => { if (node.classList.contains("active")) { node.classList.remove("active"); node.classList.add("visited"); } });
        nodes[key].classList.add("active");
        if (key === "input") body.querySelector("[data-show-n]").textContent = n;
        if (key === "check") message.textContent = `${n} % 2 = ${((n % 2) + 2) % 2}  →  ${isEven ? "True" : "False"}`;
        if (key === "yes" || key === "no") message.textContent += `   |   ${UI.screen}: ${isEven ? even : odd}`;
        await sleep(800);
      }
    });
  };

  // ================================================================ ōzgaruvçi qutilari
  WIDGETS["variable-box"] = (root) => {
    const body = frame(root, "📦", L("Ōzgaruvçi — nomlangan quti", "Переменная — именованная коробка", "A variable is a named box"),
      L("“Keyingi qadam”ni bosing: har bir qator xotiradagi qutilarni qanday ōzgartirişini kuzating.", "Нажимайте «Следующий шаг»: смотрите, как каждая строка меняет коробки в памяти.", "Press “Next step”: watch how each line changes the boxes in memory."));
    const [age, name, score] = [L("yoş", "age", "age"), L("ism", "name", "name"), L("ball", "score", "score")];
    const [n1, n2] = [L("Ali", "Аня", "Alex"), L("Vali", "Олег", "Sam")];
    const program = [
      { code: `${age} = 12`, name: age, value: () => 12 },
      { code: `${name} = "${n1}"`, name, value: () => n1 },
      { code: `${age} = ${age} + 1`, name: age, value: (m) => m[age] + 1, note: L("Avval ōng tomon hisoblanadi: 12 + 1 = 13", "Сначала вычисляется правая часть: 12 + 1 = 13", "The right side is calculated first: 12 + 1 = 13") },
      { code: `${score} = ${age} * 2`, name: score, value: (m) => m[age] * 2, note: L(`${age} qutisidan qiymat ōqiladi: 13 * 2 = 26`, `Значение берётся из коробки ${age}: 13 * 2 = 26`, `The value is read from the ${age} box: 13 * 2 = 26`) },
      { code: `${name} = "${n2}"`, name, value: () => n2, note: L("Eski qiymat ōçadi, yangisi yoziladi", "Старое значение стирается, записывается новое", "The old value is erased and the new one is written") },
      { code: `print(${name}, ${age}, ${score})`, print: (m) => `${m[name]} ${m[age]} ${m[score]}` },
    ];
    body.innerHTML = `<div class="w-split">${codeLines(program.map((step) => step.code))}
      <div><div class="w-subtitle">${UI.memory}</div><div class="var-shelf"></div><div class="w-subtitle">${UI.screen}</div><pre class="w-output"></pre></div></div>
      <p class="w-message" aria-live="polite"></p>
      <div class="w-actions"><button class="btn btn-primary" data-step>${UI.next}</button><button class="btn btn-soft" data-reset>${UI.restart}</button></div>`;
    const shelf = body.querySelector(".var-shelf");
    const output = body.querySelector(".w-output");
    const message = body.querySelector(".w-message");
    const stepButton = body.querySelector("[data-step]");
    let memory = {};
    let position = 0;
    function reset() {
      memory = {};
      position = 0;
      shelf.innerHTML = `<span class="w-empty">${UI.empty}</span>`;
      output.textContent = "";
      message.textContent = "";
      stepButton.disabled = false;
      highlightLine(body, -1);
    }
    stepButton.addEventListener("click", () => {
      const step = program[position];
      highlightLine(body, position);
      shelf.querySelector(".w-empty")?.remove();
      if (step.print) {
        output.textContent += `${step.print(memory)}\n`;
        flash(output);
        message.textContent = L("print() qutilardagi qiymatlarni ekranga çiqaradi.", "print() выводит значения из коробок на экран.", "print() shows the values from the boxes on the screen.");
      } else {
        const value = step.value(memory);
        let box = shelf.querySelector(`[data-var="${step.name}"]`);
        if (!box) {
          box = document.createElement("div");
          box.className = "var-box appear";
          box.dataset.var = step.name;
          box.innerHTML = `<div class="var-lid"></div><div class="var-value"></div><div class="var-name">${step.name}</div>`;
          shelf.append(box);
        } else {
          const ghost = box.querySelector(".var-value").cloneNode(true);
          ghost.className = "var-value ghost";
          box.append(ghost);
          setTimeout(() => ghost.remove(), 700);
        }
        memory[step.name] = value;
        const valueNode = box.querySelector(".var-value");
        valueNode.textContent = pyRepr(value);
        flash(valueNode, "drop");
        box.classList.toggle("is-text", typeof value === "string");
        message.textContent = step.note || L(`“${step.name}” nomli qutiga ${pyRepr(value)} qiymati joylandi.`, `В коробку «${step.name}» положено значение ${pyRepr(value)}.`, `The value ${pyRepr(value)} was put into the “${step.name}” box.`);
      }
      position += 1;
      if (position >= program.length) stepButton.disabled = true;
    });
    body.querySelector("[data-reset]").addEventListener("click", reset);
    reset();
  };

  // ================================================================ turini aniqlaş
  WIDGETS["type-checker"] = (root) => {
    const body = frame(root, "🏷️", L("type() — qiymatning turi qanday?", "type() — какого типа значение?", "type() — what type is this value?"),
      L("Istalgan qiymatni yozing yoki misollardan birini bosing.", "Введите любое значение или нажмите на пример.", "Type any value or click one of the examples."));
    const examples = ["42", "3.14", L('"salom"', '"привет"', '"hello"'), "True", '"42"', "-7", "0.5", "False", "[1, 2, 3]", "'A'"];
    body.innerHTML = `
      <div class="type-input"><code>type(</code><input type="text" value="42" spellcheck="false" aria-label="value" data-value><code>)</code></div>
      <div class="type-result" aria-live="polite"><span class="type-arrow">→</span><span class="type-badge"></span><p class="type-explain"></p></div>
      <div class="chip-row">${examples.map((value) => `<button type="button" class="chip" data-example="${esc(value)}">${esc(value)}</button>`).join("")}</div>`;
    const input = body.querySelector("[data-value]");
    const badge = body.querySelector(".type-badge");
    const explain = body.querySelector(".type-explain");
    function detect(text) {
      const value = text.trim();
      if (/^-?\d+$/.test(value)) return ["int", L("Butun son: nuqtasiz, qōştirnoqsiz. Masalan, yoş yoki ōquvçilar soni.", "Целое число: без точки и кавычек. Например, возраст или число учеников.", "A whole number: no dot, no quotes. For example, an age or a number of students.")];
      if (/^-?(\d+\.\d*|\.\d+)$/.test(value)) return ["float", L("Kasr (haqiqiy) son: nuqtasi bor. Masalan, bōy uzunligi 1.55 m.", "Дробное число: есть точка. Например, рост 1.55 м.", "A decimal number: it has a dot. For example, a height of 1.55 m.")];
      if (/^(["']).*\1$/.test(value)) return ["str", /^["']-?\d+(\.\d+)?["']$/.test(value) ? L("Diqqat! Raqam qōştirnoq içida — bu matn (str), son emas.", "Внимание! Цифры в кавычках — это строка (str), а не число.", "Careful! Digits inside quotes are text (str), not a number.") : L("Matn (string): qōştirnoq içidagi belgilar.", "Строка (string): символы в кавычках.", "Text (string): characters inside quotes.")];
      if (value === "True" || value === "False") return ["bool", L("Mantiqiy qiymat: faqat True yoki False. Katta harf bilan yoziladi!", "Логическое значение: только True или False. Пишется с большой буквы!", "A Boolean: only True or False. Written with a capital letter!")];
      if (/^\[.*\]$/.test(value)) return ["list", L("Rōyxat: kvadrat qavs içida bir neçta qiymat (5-bob).", "Список: несколько значений в квадратных скобках (глава 5).", "A list: several values in square brackets (chapter 5).")];
      if (value === "true" || value === "false") return ["?", L("Python’da True va False katta harf bilan boşlanadi.", "В Python True и False пишутся с большой буквы.", "In Python, True and False start with a capital letter.")];
      if (/^[A-Za-z_]\w*$/.test(value)) return ["?", L("Bu qiymat emas, ōzgaruvçi nomiga ōxşaydi. Matn bōlsa, qōştirnoq qōying.", "Это не значение, а похоже на имя переменной. Если это текст — добавьте кавычки.", "This looks like a variable name, not a value. If it is text, add quotes.")];
      return ["?", L("Bunday qiymatni tanimadim. Son, qōştirnoqdagi matn yoki True/False yozib kōring.", "Не узнаю такое значение. Попробуйте число, текст в кавычках или True/False.", "I don’t recognise this value. Try a number, quoted text, or True/False.")];
    }
    function update() {
      const [type, text] = detect(input.value);
      badge.textContent = type;
      badge.className = `type-badge t-${type === "?" ? "q" : type}`;
      explain.textContent = text;
      flash(badge, "pop");
    }
    input.addEventListener("input", update);
    body.querySelector(".chip-row").addEventListener("click", (event) => {
      const chip = event.target.closest("[data-example]");
      if (!chip) return;
      input.value = chip.dataset.example;
      update();
    });
    update();
  };

  // ================================================================ arifmetik amallar
  WIDGETS["operator-explorer"] = (root) => {
    const body = frame(root, "🧮", L("Arifmetik amallar laboratoriyasi", "Лаборатория арифметики", "Arithmetic lab"),
      L("a va b ni ōzgartiring — barça amallar natijasi darhol yangilanadi.", "Меняйте a и b — результаты всех операций обновятся сразу.", "Change a and b — all results update instantly."));
    body.innerHTML = `
      <div class="w-controls"><label>a = <input type="number" value="17" data-a></label><label>b = <input type="number" value="5" data-b></label></div>
      <div class="op-grid"></div>`;
    const ops = [
      ["+", L("Qōşiş", "Сложение", "Addition"), (a, b) => a + b],
      ["-", L("Ayiriş", "Вычитание", "Subtraction"), (a, b) => a - b],
      ["*", L("Kōpaytiriş", "Умножение", "Multiplication"), (a, b) => a * b],
      ["/", L("Bōliş (doim float)", "Деление (всегда float)", "Division (always float)"), (a, b) => (b === 0 ? null : a / b)],
      ["//", L("Butun bōliş", "Целочисленное деление", "Floor division"), (a, b) => (b === 0 ? null : Math.floor(a / b))],
      ["%", L("Qoldiq", "Остаток", "Remainder"), (a, b) => (b === 0 ? null : ((a % b) + b) % b)],
      ["**", L("Darajaga kōtariş", "Возведение в степень", "Power"), (a, b) => (Math.abs(b) > 50 ? null : a ** b)],
    ];
    const grid = body.querySelector(".op-grid");
    const zero = L(" — 0 ga bōlib bōlmaydi", " — делить на 0 нельзя", " — can’t divide by 0");
    function format(value, op) {
      if (value === null) return L("Xato!", "Ошибка!", "Error!");
      if (op === "/") return Number.isInteger(value) ? `${value}.0` : String(Math.round(value * 1e6) / 1e6);
      return String(value);
    }
    function update() {
      const a = Math.trunc(Number(body.querySelector("[data-a]").value) || 0);
      const b = Math.trunc(Number(body.querySelector("[data-b]").value) || 0);
      grid.innerHTML = ops.map(([op, label, fn]) => {
        const value = fn(a, b);
        return `<div class="op-card${value === null ? " bad" : ""}"><code>${a} ${op} ${b}</code><strong>${format(value, op)}</strong><small>${label}${value === null && b === 0 ? zero : ""}</small></div>`;
      }).join("");
      grid.querySelectorAll("strong").forEach((node) => flash(node, "pop"));
    }
    body.querySelectorAll("input").forEach((input) => input.addEventListener("input", update));
    update();
  };

  // ================================================================ taqqoslaş (tarozi)
  WIDGETS.compare = (root) => {
    const body = frame(root, "⚖️", L("Taqqoslaş tarozisi", "Весы сравнения", "Comparison scales"),
      L("Sonlarni va amalni tanlang — natija True yoki False bōladi.", "Выберите числа и операцию — результат будет True или False.", "Pick numbers and an operator — the result is True or False."));
    body.innerHTML = `
      <div class="scale"><div class="scale-beam"><span class="pan left"><b data-a-show>7</b></span><span class="pan right"><b data-b-show>4</b></span></div><div class="scale-stand"></div></div>
      <div class="w-controls compare-controls">
        <label>a <input type="range" min="0" max="20" value="7" data-a></label>
        <select data-op aria-label="operator"><option>&gt;</option><option>&lt;</option><option>==</option><option>!=</option><option>&gt;=</option><option>&lt;=</option></select>
        <label>b <input type="range" min="0" max="20" value="4" data-b></label>
      </div>
      <div class="compare-result"><code data-expr></code><span class="bool-badge" data-result></span></div>`;
    const beam = body.querySelector(".scale-beam");
    function update() {
      const a = Number(body.querySelector("[data-a]").value);
      const b = Number(body.querySelector("[data-b]").value);
      const op = body.querySelector("[data-op]").value;
      const result = { ">": a > b, "<": a < b, "==": a === b, "!=": a !== b, ">=": a >= b, "<=": a <= b }[op];
      body.querySelector("[data-a-show]").textContent = a;
      body.querySelector("[data-b-show]").textContent = b;
      beam.style.setProperty("--tilt", `${Math.max(-14, Math.min(14, (b - a) * 1.6))}deg`);
      body.querySelector("[data-expr]").textContent = `${a} ${op} ${b}`;
      const badge = body.querySelector("[data-result]");
      badge.textContent = result ? "True" : "False";
      badge.className = `bool-badge ${result ? "is-true" : "is-false"}`;
      flash(badge, "pop");
    }
    body.querySelectorAll("input, select").forEach((input) => input.addEventListener("input", update));
    update();
  };

  // ================================================================ baho (if/elif/else)
  WIDGETS["grade-checker"] = (root) => {
    const body = frame(root, "🎓", L("if / elif / else: qaysi şoxça bajariladi?", "if / elif / else: какая ветка выполнится?", "if / elif / else: which branch runs?"),
      L("Ballni ōzgartirib “Tekşiriş”ni bosing. Python şartlarni yuqoridan pastga tekşiradi.", "Измените балл и нажмите «Проверить». Python проверяет условия сверху вниз.", "Change the score and press “Check”. Python checks conditions from top to bottom."));
    const v = L("ball", "score", "score");
    const marks = [L("5 - A’lo", "5 - Отлично", "5 - Excellent"), L("4 - Yaxşi", "4 - Хорошо", "4 - Good"), L("3 - Qoniqarli", "3 - Удовлетворительно", "3 - Fair"), L("2 - Qoniqarsiz", "2 - Неудовлетворительно", "2 - Poor")];
    const lines = [`${v} = ?`, `if ${v} >= 86:`, `    print("${marks[0]}")`, `elif ${v} >= 71:`, `    print("${marks[1]}")`, `elif ${v} >= 56:`, `    print("${marks[2]}")`, "else:", `    print("${marks[3]}")`];
    body.innerHTML = `<div class="w-controls"><label>${v} = <input type="range" min="0" max="100" value="78" data-score> <b data-score-show>78</b></label><button class="btn btn-primary" data-go>▶ ${L("Tekşiriş", "Проверить", "Check")}</button></div>
      <div class="w-split">${codeLines(lines)}<div><div class="w-subtitle">${L("Tekşiruvlar", "Проверки", "Checks")}</div><ul class="check-log"></ul><div class="w-subtitle">${UI.screen}</div><pre class="w-output"></pre></div></div>`;
    const run = runner();
    const slider = body.querySelector("[data-score]");
    const log = body.querySelector(".check-log");
    const output = body.querySelector(".w-output");
    slider.addEventListener("input", () => { body.querySelector("[data-score-show]").textContent = slider.value; });
    body.querySelector("[data-go]").addEventListener("click", async () => {
      const myRun = run.start();
      const score = Number(slider.value);
      setLine(body, 0, `${v} = ${score}`);
      log.innerHTML = "";
      output.textContent = "";
      const checks = [[1, 86, 2, marks[0]], [3, 71, 4, marks[1]], [5, 56, 6, marks[2]]];
      highlightLine(body, 0);
      await sleep(500);
      for (const [line, limit, printLine, text] of checks) {
        if (!run.alive(myRun)) return;
        highlightLine(body, line);
        const ok = score >= limit;
        log.insertAdjacentHTML("beforeend", `<li class="${ok ? "ok" : "no"}">${score} >= ${limit} → <b>${ok ? "True" : "False"}</b></li>`);
        await sleep(750);
        if (ok) {
          highlightLine(body, printLine);
          output.textContent = text;
          flash(output);
          log.insertAdjacentHTML("beforeend", `<li class="info">${L("Qolgan şartlar tekşirilmaydi!", "Остальные условия не проверяются!", "The remaining conditions are skipped!")}</li>`);
          return;
        }
      }
      if (!run.alive(myRun)) return;
      highlightLine(body, 7);
      await sleep(500);
      highlightLine(body, 8);
      log.insertAdjacentHTML("beforeend", `<li class="info">${L("Heç bir şart bajarilmadi → else", "Ни одно условие не выполнено → else", "No condition was true → else")}</li>`);
      output.textContent = marks[3];
      flash(output);
    });
  };

  // ================================================================ for sikli
  WIDGETS["loop-animator"] = (root) => {
    const done = L("Tamom!", "Готово!", "Done!");
    const body = frame(root, "🔁", L("for sikli qadam-baqadam", "Цикл for по шагам", "The for loop step by step"),
      L("n ni tanlang va siklni işga tuşiring. i har aylanişda keyingi qiymatni oladi.", "Выберите n и запустите цикл. На каждом шаге i получает следующее значение.", "Choose n and run the loop. On each pass, i takes the next value."));
    const lines = ["for i in range(n):", '    print(i, "⭐" * (i + 1))', `print("${done}")`];
    body.innerHTML = `
      <div class="w-controls"><label>n = <input type="number" min="1" max="8" value="4" data-n></label><button class="btn btn-primary" data-go>${UI.run}</button>
        <label class="speed">${L("Tezlik", "Скорость", "Speed")} <input type="range" min="1" max="5" value="3" data-speed></label></div>
      <div class="range-row" aria-label="range(n)"></div>
      <div class="w-split">${codeLines(lines)}<div><div class="w-subtitle">${L("i qiymati", "Значение i", "Value of i")}</div><div class="loop-i"><span data-i>—</span></div><div class="w-subtitle">${UI.screen}</div><pre class="w-output"></pre></div></div>`;
    const run = runner();
    const rangeRow = body.querySelector(".range-row");
    const output = body.querySelector(".w-output");
    const iBox = body.querySelector("[data-i]");
    const nInput = body.querySelector("[data-n]");
    const drawRange = () => {
      const n = Math.max(1, Math.min(8, Number(nInput.value) || 1));
      rangeRow.innerHTML = `<code>range(${n})</code>${Array.from({ length: n }, (_, i) => `<span class="range-cell" data-cell="${i}">${i}</span>`).join("")}`;
      return n;
    };
    const addLine = (text) => output.append(Object.assign(document.createElement("span"), { className: "out-line", textContent: `${text}\n` }));
    nInput.addEventListener("input", drawRange);
    body.querySelector("[data-go]").addEventListener("click", async () => {
      const myRun = run.start();
      const n = drawRange();
      output.textContent = "";
      const delay = () => 1400 / Number(body.querySelector("[data-speed]").value);
      for (let i = 0; i < n; i += 1) {
        if (!run.alive(myRun)) return;
        highlightLine(body, 0);
        rangeRow.querySelectorAll(".range-cell").forEach((cell) => cell.classList.toggle("current", Number(cell.dataset.cell) === i));
        rangeRow.querySelector(`[data-cell="${i}"]`).classList.add("used");
        iBox.textContent = i;
        flash(iBox.parentElement, "pop");
        await sleep(delay());
        if (!run.alive(myRun)) return;
        highlightLine(body, 1);
        addLine(`${i} ${"⭐".repeat(i + 1)}`);
        await sleep(delay());
      }
      if (!run.alive(myRun)) return;
      rangeRow.querySelectorAll(".range-cell").forEach((cell) => cell.classList.remove("current"));
      highlightLine(body, 2);
      addLine(done);
    });
    drawRange();
  };

  // ================================================================ while sikli (raketa)
  WIDGETS["while-rocket"] = (root) => {
    const body = frame(root, "🚀", L("while sikli: raketa uçiriş", "Цикл while: запуск ракеты", "The while loop: rocket launch"),
      L("Boşlanḡiç sonni tanlang. Sikl n > 0 şarti True bōlgunça takrorlanadi.", "Выберите начальное число. Цикл повторяется, пока условие n > 0 истинно.", "Choose a starting number. The loop repeats while n > 0 is True."));
    const lines = ["n = ?", "while n > 0:", "    print(n)", "    n = n - 1", 'print("Start! 🚀")'];
    body.innerHTML = `
      <div class="w-controls"><label>n = <input type="number" min="1" max="10" value="5" data-n></label><button class="btn btn-primary" data-go>▶ ${L("Uçiriş", "Запуск", "Launch")}</button></div>
      <div class="w-split">${codeLines(lines)}
        <div class="rocket-pad"><div class="rocket-count" data-count>5</div><div class="rocket-cond" data-cond>n > 0 ?</div><div class="rocket" data-rocket>🚀</div><div class="rocket-smoke" data-smoke></div></div></div>
      <pre class="w-output"></pre>`;
    const run = runner();
    const count = body.querySelector("[data-count]");
    const cond = body.querySelector("[data-cond]");
    const rocket = body.querySelector("[data-rocket]");
    const output = body.querySelector(".w-output");
    body.querySelector("[data-go]").addEventListener("click", async () => {
      const myRun = run.start();
      let n = Math.max(1, Math.min(10, Number(body.querySelector("[data-n]").value) || 1));
      setLine(body, 0, `n = ${n}`);
      rocket.classList.remove("launch");
      body.querySelector("[data-smoke]").classList.remove("on");
      output.textContent = "";
      highlightLine(body, 0);
      count.textContent = n;
      await sleep(500);
      for (;;) {
        if (!run.alive(myRun)) return;
        highlightLine(body, 1);
        const ok = n > 0;
        cond.textContent = `${n} > 0 → ${ok ? "True" : "False"}`;
        cond.className = `rocket-cond ${ok ? "ok" : "no"}`;
        await sleep(650);
        if (!ok) break;
        highlightLine(body, 2);
        output.textContent += `${n}\n`;
        count.textContent = n;
        flash(count, "pop");
        await sleep(550);
        highlightLine(body, 3);
        n -= 1;
        await sleep(450);
      }
      if (!run.alive(myRun)) return;
      highlightLine(body, 4);
      output.textContent += "Start! 🚀\n";
      count.textContent = "🔥";
      body.querySelector("[data-smoke]").classList.add("on");
      rocket.classList.add("launch");
      const box = rocket.getBoundingClientRect();
      window.ydConfetti?.(box.left + 20, box.top, 30);
    });
  };

  // ================================================================ rōyxat
  WIDGETS["list-visual"] = (root) => {
    const body = frame(root, "🗂️", L("Rōyxat içida nima bor?", "Что внутри списка?", "What’s inside a list?"),
      L("Tugmalar bilan rōyxatni ōzgartiring. Har bir katak ustida — indeks (0 dan), ostida — manfiy indeks.", "Меняйте список кнопками. Над ячейкой — индекс (с 0), под ней — отрицательный индекс.", "Change the list with the buttons. Above each cell is its index (from 0), below is the negative index."));
    const icons = ["🍎", "🍐", "🍇", "🍌", "🍊", "🍑", "🍒", "🍉"];
    const words = L(["olma", "nok", "uzum", "banan", "apelsin", "şaftoli", "olça", "tarvuz"],
      ["яблоко", "груша", "виноград", "банан", "апельсин", "персик", "вишня", "арбуз"],
      ["apple", "pear", "grape", "banana", "orange", "peach", "cherry", "melon"]);
    const emoji = Object.fromEntries(words.map((word, i) => [word, icons[i]]));
    const v = L("mevalar", "fruits", "fruits");
    let items = words.slice(0, 3);
    const full = L("Joy tugadi — avval pop() qiling.", "Места нет — сначала сделайте pop().", "No more room — pop() first.");
    body.innerHTML = `
      <div class="list-code"><code data-repr></code><span class="list-len" data-len></span></div>
      <div class="list-cells" aria-live="polite"></div>
      <div class="chip-row list-buttons">
        <button class="chip" data-op="append">${v}.append(…)</button><button class="chip" data-op="insert">${v}.insert(0, …)</button>
        <button class="chip" data-op="pop">${v}.pop()</button><button class="chip" data-op="sort">${v}.sort()</button><button class="chip" data-op="reverse">${v}.reverse()</button>
      </div>
      <div class="w-controls"><label>${v}[ <input type="number" value="0" data-index> ]</label><button class="btn btn-soft" data-get>${L("Qiymatni oliş", "Получить значение", "Get the value")}</button></div>
      <p class="w-message" aria-live="polite"></p>`;
    const cells = body.querySelector(".list-cells");
    const message = body.querySelector(".w-message");
    function render(changed) {
      body.querySelector("[data-repr]").textContent = `${v} = [${items.map((item) => `"${item}"`).join(", ")}]`;
      body.querySelector("[data-len]").textContent = `len(${v}) → ${items.length}`;
      cells.innerHTML = items.length
        ? items.map((item, i) => `<div class="list-cell${changed === i ? " new" : ""}" data-cell="${i}"><span class="idx">${i}</span><span class="val">${emoji[item] || "❓"}<small>${item}</small></span><span class="idx neg">${i - items.length}</span></div>`).join("")
        : `<span class="w-empty">[]</span>`;
    }
    body.querySelector(".list-buttons").addEventListener("click", async (event) => {
      const op = event.target.closest("[data-op]")?.dataset.op;
      if (!op) return;
      message.className = "w-message";
      const fresh = words.find((word) => !items.includes(word)) || words[0];
      if ((op === "append" || op === "insert") && items.length >= 8) { message.textContent = full; return; }
      if (op === "append") { items.push(fresh); render(items.length - 1); message.textContent = L(`append("${fresh}") — oxiriga qōşdi.`, `append("${fresh}") — добавил в конец.`, `append("${fresh}") — added to the end.`); }
      if (op === "insert") { items.unshift(fresh); render(0); message.textContent = L(`insert(0, "${fresh}") — boşiga qōşdi, qolganlarning indeksi 1 taga oşdi.`, `insert(0, "${fresh}") — добавил в начало, индексы остальных выросли на 1.`, `insert(0, "${fresh}") — added at the start; the other indexes grew by 1.`); }
      if (op === "pop") {
        if (!items.length) { message.textContent = L("IndexError: bōş rōyxatdan olib bōlmaydi.", "IndexError: нельзя взять из пустого списка.", "IndexError: can’t pop from an empty list."); return; }
        cells.lastElementChild.classList.add("leaving");
        await sleep(350);
        const removed = items.pop();
        render();
        message.textContent = L(`pop() → "${removed}" — oxirgi element olib taşlandi.`, `pop() → "${removed}" — последний элемент удалён.`, `pop() → "${removed}" — the last item was removed.`);
      }
      if (op === "sort" || op === "reverse") {
        if (op === "sort") items.sort((a, b) => a.localeCompare(b)); else items.reverse();
        render();
        cells.querySelectorAll(".list-cell").forEach((cell) => flash(cell, "shuffle"));
        message.textContent = op === "sort" ? L("sort() — alifbo tartibida joyladi.", "sort() — упорядочил по алфавиту.", "sort() — put them in alphabetical order.") : L("reverse() — teskari tartibga ōgirdi.", "reverse() — развернул в обратном порядке.", "reverse() — flipped the order.");
      }
    });
    body.querySelector("[data-get]").addEventListener("click", () => {
      const index = Math.trunc(Number(body.querySelector("[data-index]").value) || 0);
      cells.querySelectorAll(".list-cell").forEach((cell) => cell.classList.remove("picked"));
      const real = index < 0 ? items.length + index : index;
      if (real < 0 || real >= items.length) {
        message.className = "w-message error";
        message.textContent = `${v}[${index}] → IndexError: ` + L(`rōyxatda ${items.length} ta element bor, indekslar 0 dan ${items.length - 1} gaça.`, `в списке ${items.length} эл., индексы от 0 до ${items.length - 1}.`, `the list has ${items.length} items, indexes 0 to ${items.length - 1}.`);
        flash(cells, "shake");
        return;
      }
      message.className = "w-message success";
      message.textContent = `${v}[${index}] → "${items[real]}"`;
      cells.querySelector(`[data-cell="${real}"]`).classList.add("picked");
    });
    render();
  };

  // ================================================================ funksiya maşinasi
  WIDGETS["function-machine"] = (root) => {
    const body = frame(root, "⚙️", L("Funksiya — kiriş va çiqişi bor maşina", "Функция — машина со входом и выходом", "A function is a machine with an input and an output"),
      L("Funksiyani tanlang, qiymat bering va maşina işlaşini kuzating.", "Выберите функцию, задайте значение и посмотрите, как работает машина.", "Choose a function, give it a value, and watch the machine work."));
    const num = (v) => { const n = Number(v); return Number.isFinite(n) && v.trim() !== "" ? n : null; };
    const hello = L("Salom", "Привет", "Hello");
    const functions = [
      { name: L("kvadrat", "square", "square"), p: "n", ret: "n * n", arg: "4", run: (v) => (num(v) === null ? null : num(v) ** 2), error: L("Son kiriting", "Введите число", "Enter a number") },
      { name: L("ikki_barobar", "double", "double"), p: "n", ret: "n * 2", arg: "7", run: (v) => (num(v) === null ? null : num(v) * 2), error: L("Son kiriting", "Введите число", "Enter a number") },
      { name: L("salomlaş", "greet", "greet"), p: L("ism", "name", "name"), ret: `"${hello}, " + ${L("ism", "name", "name")} + "!"`, arg: L("Lola", "Маша", "Mia"), text: true, run: (v) => (v.trim() ? `"${hello}, ${v.trim()}!"` : null), error: L("Ism kiriting", "Введите имя", "Enter a name") },
      { name: L("juftmi", "is_even", "is_even"), p: "n", ret: "n % 2 == 0", arg: "10", run: (v) => (Number.isInteger(num(v)) ? (num(v) % 2 === 0 ? "True" : "False") : null), error: L("Butun son kiriting", "Введите целое число", "Enter a whole number") },
    ];
    body.innerHTML = `
      <div class="w-controls"><select data-fn aria-label="function">${functions.map((fn, i) => `<option value="${i}">${fn.name}</option>`).join("")}</select>
        <label>( <input type="text" data-arg size="8"> )</label><button class="btn btn-primary" data-go>▶ ${L("Çaqiriş", "Вызвать", "Call")}</button></div>
      <div class="machine-row">
        <div class="machine-in"><span class="token" data-in></span></div>
        <div class="machine"><div class="gear g1">⚙️</div><div class="gear g2">⚙️</div><div class="machine-name" data-name></div></div>
        <div class="machine-out"><span class="token out" data-out></span></div>
      </div>
      <div data-code></div>
      <p class="w-message" aria-live="polite"></p>`;
    const select = body.querySelector("[data-fn]");
    const arg = body.querySelector("[data-arg]");
    const machine = body.querySelector(".machine");
    const tokenIn = body.querySelector("[data-in]");
    const tokenOut = body.querySelector("[data-out]");
    const message = body.querySelector(".w-message");
    const result = L("natija", "result", "result");
    const run = runner();
    function choose() {
      const fn = functions[select.value];
      body.querySelector("[data-code]").innerHTML = codeLines([`def ${fn.name}(${fn.p}):`, `    return ${fn.ret}`, "", `${result} = ${fn.name}(...)`, `print(${result})`]);
      body.querySelector("[data-name]").textContent = `${fn.name}()`;
      arg.value = fn.arg;
      tokenIn.textContent = "";
      tokenOut.textContent = "";
      message.textContent = "";
    }
    select.addEventListener("change", choose);
    body.querySelector("[data-go]").addEventListener("click", async () => {
      const myRun = run.start();
      const fn = functions[select.value];
      const value = fn.run(arg.value);
      if (value === null) { message.className = "w-message error"; message.textContent = fn.error; return; }
      const shown = fn.text ? `"${arg.value.trim()}"` : arg.value.trim();
      setLine(body, 3, `${result} = ${fn.name}(${shown})`);
      message.className = "w-message";
      message.textContent = `${fn.name}(${shown}) …`;
      tokenOut.textContent = "";
      tokenOut.classList.remove("show");
      tokenIn.textContent = shown;
      tokenIn.classList.remove("feed");
      highlightLine(body, 3);
      void tokenIn.offsetWidth;
      tokenIn.classList.add("feed");
      await sleep(700);
      if (!run.alive(myRun)) return;
      machine.classList.add("working");
      highlightLine(body, 1);
      await sleep(1100);
      if (!run.alive(myRun)) return;
      machine.classList.remove("working");
      tokenOut.textContent = value;
      tokenOut.classList.add("show");
      highlightLine(body, 4);
      message.className = "w-message success";
      message.textContent = `return ${value} → ${L("ekranda", "на экране", "printed")}: ${String(value).replace(/^"|"$/g, "")}`;
    });
    choose();
  };

  // ================================================================ kōpburçak (toşbaqa)
  WIDGETS["polygon-turtle"] = (root) => {
    const body = frame(root, "🐢", L("Toşbaqa kōpburçak çizadi", "Черепаха рисует многоугольник", "The turtle draws a polygon"),
      L("Tomonlar sonini tanlang: buriliş burçagi 360 / n formulasi bilan hisoblanadi.", "Выберите число сторон: угол поворота считается по формуле 360 / n.", "Choose the number of sides: the turning angle is 360 / n."));
    body.innerHTML = `
      <div class="w-controls"><label>${L("Tomonlar", "Стороны", "Sides")}: <input type="range" min="3" max="12" value="5" data-sides> <b data-sides-show>5</b></label>
        <label>${L("Uzunlik", "Длина", "Length")}: <input type="range" min="30" max="110" value="80" data-len> <b data-len-show>80</b></label>
        <button class="btn btn-primary" data-go>▶ ${L("Çiziş", "Нарисовать", "Draw")}</button></div>
      <div class="w-split"><canvas class="turtle-mini" width="320" height="320" aria-label="turtle"></canvas><div data-code></div></div>`;
    const canvas = body.querySelector("canvas");
    const ctx = canvas.getContext("2d");
    const run = runner();
    function settings() {
      const sides = Number(body.querySelector("[data-sides]").value);
      const length = Number(body.querySelector("[data-len]").value);
      body.querySelector("[data-sides-show]").textContent = sides;
      body.querySelector("[data-len-show]").textContent = length;
      const angle = Math.round((360 / sides) * 100) / 100;
      body.querySelector("[data-code]").innerHTML = codeLines(["import turtle", "t = turtle.Turtle()", `for i in range(${sides}):`, `    t.forward(${length})`, `    t.left(${angle})   # 360 / ${sides}`]);
      return { sides, length, angle: 360 / sides };
    }
    function drawTurtle(x, y, heading) {
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate((-heading * Math.PI) / 180);
      ctx.fillStyle = "#16a36a";
      ctx.beginPath();
      ctx.moveTo(12, 0); ctx.lineTo(-7, 7); ctx.lineTo(-3, 0); ctx.lineTo(-7, -7); ctx.closePath();
      ctx.fill();
      ctx.restore();
    }
    async function draw() {
      const myRun = run.start();
      const { sides, length, angle } = settings();
      const accent = getComputedStyle(document.documentElement).getPropertyValue("--accent").trim() || "#4f46e5";
      const radius = length / (2 * Math.sin(Math.PI / sides));
      let x = 160 - length / 2;
      let y = 160 + radius * Math.cos(Math.PI / sides);
      let heading = 0;
      const segments = [];
      const paint = (extra) => {
        ctx.clearRect(0, 0, 320, 320);
        ctx.lineWidth = 3;
        ctx.lineCap = "round";
        ctx.strokeStyle = accent;
        [...segments, ...(extra ? [extra] : [])].forEach(([ax, ay, bx, by]) => { ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke(); });
      };
      for (let s = 0; s < sides; s += 1) {
        highlightLine(body, 3);
        const rad = (heading * Math.PI) / 180;
        const tx = x + Math.cos(rad) * length;
        const ty = y - Math.sin(rad) * length;
        const steps = reducedMotion ? 1 : 18;
        for (let k = 1; k <= steps; k += 1) {
          if (!run.alive(myRun)) return;
          const px = x + ((tx - x) * k) / steps;
          const py = y + ((ty - y) * k) / steps;
          paint([x, y, px, py]);
          drawTurtle(px, py, heading);
          await sleep(16);
        }
        segments.push([x, y, tx, ty]);
        x = tx; y = ty;
        highlightLine(body, 4);
        heading += angle;
        if (!run.alive(myRun)) return;
        paint();
        drawTurtle(x, y, heading);
        await sleep(120);
      }
      highlightLine(body, -1);
    }
    body.querySelectorAll("input").forEach((input) => input.addEventListener("input", settings));
    body.querySelector("[data-go]").addEventListener("click", draw);
    settings();
    draw();
  };

  // ================================================================ sonni top
  WIDGETS["guess-number"] = (root) => {
    const body = frame(root, "🎯", L("“Sonni top” ōyini", "Игра «Угадай число»", "“Guess the number” game"),
      L("Kompyuter 1 dan 100 gaça son ōyladi. Topişga harakat qiling — yoki kompyuterning ōzi qanday topişini kōring.", "Компьютер загадал число от 1 до 100. Попробуйте угадать — или посмотрите, как угадывает сам компьютер.", "The computer picked a number from 1 to 100. Try to guess it — or watch how the computer finds it."));
    body.innerHTML = `
      <div class="w-controls"><label>${L("Taxmin", "Догадка", "Guess")}: <input type="number" min="1" max="100" data-guess></label><button class="btn btn-primary" data-try>${L("Tekşiriş", "Проверить", "Check")}</button>
        <button class="btn btn-soft" data-auto>🤖 ${L("Kompyuter topsin", "Пусть угадает компьютер", "Let the computer guess")}</button><button class="btn btn-ghost" data-new>↺ ${L("Yangi son", "Новое число", "New number")}</button></div>
      <div class="number-line"><div class="nl-range" data-range></div><div class="nl-marks"></div></div>
      <p class="w-message" aria-live="polite"></p><ol class="guess-log"></ol>`;
    const message = body.querySelector(".w-message");
    const log = body.querySelector(".guess-log");
    const range = body.querySelector("[data-range]");
    const input = body.querySelector("[data-guess]");
    const run = runner();
    let secret, low, high, tries, finished;
    function reset() {
      run.stop();
      secret = 1 + Math.floor(Math.random() * 100);
      low = 1; high = 100; tries = 0; finished = false;
      log.innerHTML = "";
      body.querySelector(".nl-marks").innerHTML = "";
      message.className = "w-message";
      message.textContent = L("Men son ōyladim. Topa olasizmi?", "Я загадал число. Угадаете?", "I’ve picked a number. Can you guess it?");
      drawRange();
    }
    function drawRange() {
      range.style.left = `${low - 1}%`;
      range.style.width = `${high - low + 1}%`;
      range.dataset.label = `${low} … ${high}`;
    }
    function guess(value) {
      if (finished || !Number.isInteger(value) || value < 1 || value > 100) { message.textContent = L("1 dan 100 gaça butun son kiriting.", "Введите целое число от 1 до 100.", "Enter a whole number from 1 to 100."); return; }
      tries += 1;
      const mark = document.createElement("span");
      mark.className = "nl-mark";
      mark.style.left = `${value - 0.5}%`;
      mark.textContent = value;
      body.querySelector(".nl-marks").append(mark);
      let text;
      message.className = "w-message";
      if (value < secret) { low = Math.max(low, value + 1); text = L(`${value} — kiçik. Kattaroq son ayting ⬆`, `${value} — мало. Больше ⬆`, `${value} is too small. Go higher ⬆`); }
      else if (value > secret) { high = Math.min(high, value - 1); text = L(`${value} — katta. Kiçikroq son ayting ⬇`, `${value} — много. Меньше ⬇`, `${value} is too big. Go lower ⬇`); }
      else {
        finished = true; low = high = value; mark.classList.add("hit");
        text = L(`🎉 Topdingiz! Son ${secret} edi. Urinişlar: ${tries}.`, `🎉 Угадали! Это было ${secret}. Попыток: ${tries}.`, `🎉 You got it! It was ${secret}. Tries: ${tries}.`);
        message.className = "w-message success";
        const box = mark.getBoundingClientRect();
        window.ydConfetti?.(box.left, box.top, 40);
      }
      message.textContent = text;
      log.insertAdjacentHTML("beforeend", `<li>${esc(text)}</li>`);
      drawRange();
    }
    body.querySelector("[data-try]").addEventListener("click", () => { guess(Math.trunc(Number(input.value))); input.select(); });
    input.addEventListener("keydown", (event) => { if (event.key === "Enter") body.querySelector("[data-try]").click(); });
    body.querySelector("[data-new]").addEventListener("click", reset);
    body.querySelector("[data-auto]").addEventListener("click", async () => {
      reset();
      const myRun = run.start();
      message.textContent = L("Kompyuter har safar oraliqning ōrtasini aytadi (ikkiga bōlib qidiriş)…", "Компьютер каждый раз называет середину промежутка (двоичный поиск)…", "Each time the computer says the middle of the range (binary search)…");
      await sleep(900);
      while (!finished && run.alive(myRun)) {
        guess(Math.floor((low + high) / 2));
        await sleep(1000);
      }
      if (run.alive(myRun)) message.textContent += L(" Ikkiga bōlib qidiriş bilan 100 tadan son kōpi bilan 7 urinişda topiladi!", " Двоичным поиском число из 100 находится максимум за 7 попыток!", " With binary search, any number out of 100 is found in at most 7 tries!");
    });
    reset();
  };

  // ---------------------------------------------------------------- işga tuşiriş
  document.querySelectorAll("[data-widget]").forEach((root) => {
    const create = WIDGETS[root.dataset.widget];
    if (!create) {
      root.innerHTML = `<p class="w-message error">Unknown widget: ${esc(root.dataset.widget)}</p>`;
      return;
    }
    try {
      create(root);
    } catch (error) {
      console.error(error);
      root.innerHTML = `<p class="w-message error">${L("Animatsiyani yuklaşda xato yuz berdi.", "Ошибка при загрузке анимации.", "The animation failed to load.")}</p>`;
    }
  });
  window.YD_WIDGETS = Object.keys(WIDGETS);
})();
