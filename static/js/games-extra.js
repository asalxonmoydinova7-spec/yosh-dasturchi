/* Yoş dasturçi — qōşimça ōyinlar (games.js ramkasiga ulanadi).
 * Har bir ōyin: (api, darajaIndeksi, sarlavhaElementi)
 */
(() => {
  "use strict";

  const LANG = ["uz", "ru", "en"].includes(document.documentElement.lang) ? document.documentElement.lang : "uz";
  const T = (uz, ru, en) => ({ uz, ru, en })[LANG] ?? uz;
  const S = {
    check: T("✓ Tekşiriş", "✓ Проверить", "✓ Check"),
    reset: T("↺ Qaytadan", "↺ Сначала", "↺ Reset"),
    hint: T("💡 Yordam", "💡 Подсказка", "💡 Hint"),
    tryAgain: T("Hali tōḡri emas — yana urinib kōring!", "Пока неверно — попробуйте ещё раз!", "Not quite yet — try again!"),
    correct: T("Tōḡri! ✅", "Верно! ✅", "Correct! ✅"),
    wrong: T("Notōḡri ❌", "Неверно ❌", "Wrong ❌"),
    output: T("Kutilgan natija", "Ожидаемый вывод", "Expected output"),
    moves: T("Yurişlar", "Ходы", "Moves"),
    pairs: T("Juftlar", "Пары", "Pairs"),
    mistakes: T("Xatolar", "Ошибки", "Mistakes"),
  };
  const byMistakes = (n) => (n === 0 ? 3 : n <= 2 ? 2 : 1);
  const message = (api) => {
    const node = api.el("p", "game-message");
    node.setAttribute("role", "status");
    return node;
  };
  const say = (node, text, kind) => { node.className = `game-message ${kind || ""}`; node.textContent = text; };
  const button = (api, label, cls = "button button-primary") => {
    const node = api.el("button", cls, label);
    node.type = "button";
    return node;
  };
  const bump = (node, cls) => { node.classList.remove(cls); void node.offsetWidth; node.classList.add(cls); };

  const GAMES = {};

  // ================================================================ 1. KODNI YIḠ (Parsons)
  const PARSONS_LEVELS = [
    { out: "Hello, Ali", lines: [[0, 'name = "Ali"'], [0, 'greeting = "Hello, " + name'], [0, "print(greeting)"]],
      hint: T("Avval ōzgaruvçi yaratiladi, keyin işlatiladi.", "Сначала переменная создаётся, потом используется.", "A variable must be created before it is used.") },
    { out: "15", lines: [[0, "total = 0"], [0, "for i in range(1, 6):"], [1, "total = total + i"], [0, "print(total)"]],
      hint: T("Sikl içidagi qator 1 poḡona içkariga suriladi (⇥).", "Строка внутри цикла сдвигается на один уровень (⇥).", "The line inside the loop is indented one level (⇥).") },
    { out: "adult", lines: [[0, "age = 20"], [0, "if age >= 18:"], [1, 'print("adult")'], [0, "else:"], [1, 'print("child")']],
      hint: T("else har doim if dan keyin keladi.", "else всегда идёт после if.", "else always comes after if.") },
    { out: "3\n2\n1\nGo!", lines: [[0, "n = 3"], [0, "while n > 0:"], [1, "print(n)"], [1, "n = n - 1"], [0, 'print("Go!")']],
      hint: T("Avval çiqaramiz, keyin kamaytiramiz — natijaga qarang.", "Сначала выводим, потом уменьшаем — смотрите на вывод.", "Print first, then decrease — check the expected output.") },
    { out: "25", lines: [[0, "def square(x):"], [1, "return x * x"], [0, "result = square(5)"], [0, "print(result)"]],
      hint: T("Funksiya çaqirilişidan oldin yaratilişi kerak.", "Функцию нужно определить до вызова.", "A function must be defined before it is called.") },
    { out: "8\n12\ndone", lines: [[0, "nums = [3, 8, 5, 12]"], [0, "for n in nums:"], [1, "if n % 2 == 0:"], [2, "print(n)"], [0, 'print("done")']],
      hint: T("if sikl içida, print esa if içida — ikki poḡona.", "if внутри цикла, а print внутри if — два уровня.", "if is inside the loop and print is inside if — two levels.") },
  ];

  GAMES.parsons = (api, index, header) => {
    const level = PARSONS_LEVELS[index];
    header.append(api.el("p", "level-hint", T("Qatorlarni ↑ ↓ bilan tartiblang va ⇤ ⇥ bilan çekinişni tōḡrilang.", "Расставьте строки кнопками ↑ ↓ и настройте отступы кнопками ⇤ ⇥.", "Order the lines with ↑ ↓ and fix the indentation with ⇤ ⇥.")));
    const layout = api.el("div", "parsons-layout");
    const list = api.el("ol", "parsons-list");
    const side = api.el("div", "parsons-side");
    side.append(api.el("strong", "", S.output));
    side.append(api.el("pre", "parsons-output", level.out));
    const hintNode = api.el("p", "parsons-hint muted", "");
    side.append(hintNode);
    layout.append(list, side);
    const msg = message(api);
    const actions = api.el("div", "runner-actions");
    const checkBtn = button(api, S.check);
    const hintBtn = button(api, S.hint, "button button-secondary");
    actions.append(checkBtn, hintBtn);
    api.stage.append(layout, actions, msg);

    let items = api.shuffle(level.lines.map((line, i) => ({ id: i, text: line[1], indent: 0 })));
    if (items.every((item, i) => item.id === i)) items.reverse();
    let attempts = 0;
    let hints = 0;
    function render(focus) {
      list.textContent = "";
      items.forEach((item, position) => {
        const li = api.el("li", "parsons-line");
        li.style.setProperty("--indent", item.indent);
        li.innerHTML = `<code></code><span class="parsons-buttons">
          <button type="button" data-act="out" aria-label="⇤" ${item.indent === 0 ? "disabled" : ""}>⇤</button>
          <button type="button" data-act="in" aria-label="⇥" ${item.indent === 2 ? "disabled" : ""}>⇥</button>
          <button type="button" data-act="up" aria-label="↑" ${position === 0 ? "disabled" : ""}>↑</button>
          <button type="button" data-act="down" aria-label="↓" ${position === items.length - 1 ? "disabled" : ""}>↓</button></span>`;
        li.querySelector("code").textContent = item.text;
        li.dataset.pos = position;
        if (focus === position) li.classList.add("moved");
        list.append(li);
      });
    }
    list.addEventListener("click", (event) => {
      const target = event.target.closest("[data-act]");
      if (!target) return;
      const position = Number(target.closest("li").dataset.pos);
      const act = target.dataset.act;
      let focus = position;
      if (act === "up" || act === "down") {
        const other = position + (act === "up" ? -1 : 1);
        [items[position], items[other]] = [items[other], items[position]];
        focus = other;
      } else {
        items[position].indent = Math.max(0, Math.min(2, items[position].indent + (act === "in" ? 1 : -1)));
      }
      list.querySelectorAll(".right, .wrong").forEach((node) => node.classList.remove("right", "wrong"));
      render(focus);
      list.querySelector(`[data-pos="${focus}"] [data-act="${act}"]`)?.focus();
    });
    checkBtn.addEventListener("click", () => {
      attempts += 1;
      const rows = [...list.children];
      let ok = true;
      items.forEach((item, position) => {
        const [indent, text] = level.lines[position];
        const right = item.text === text && item.indent === indent;
        ok &&= right;
        rows[position].classList.toggle("right", right);
        rows[position].classList.toggle("wrong", !right);
      });
      if (ok) {
        say(msg, S.correct, "success");
        const stars = Math.max(1, 3 - (attempts - 1) - hints);
        setTimeout(() => api.finish(stars, level.out.replace(/\n/g, " · ")), 600);
      } else {
        say(msg, S.tryAgain, "error");
      }
    });
    hintBtn.addEventListener("click", () => { hints += 1; hintNode.textContent = `💡 ${level.hint}`; hintBtn.disabled = true; });
    render();
  };

  // ================================================================ 2. XOTIRA KARTALARI
  const MEMORY_LEVELS = [
    { pairs: [["int", "42"], ["float", "3.14"], ["str", '"salom"'], ["bool", "True"], ["list", "[1, 2]"], ["None", T("heç narsa", "ничего", "nothing")]] },
    { pairs: [["print()", T("ekranga çiqariş", "вывод на экран", "show on screen")], ["input()", T("ma’lumot kiritiş", "ввод данных", "read input")], ["len()", T("uzunlik", "длина", "length")], ["int()", T("songa aylantiriş", "в целое число", "to a whole number")], ["range()", T("sonlar ketma-ketligi", "ряд чисел", "number sequence")], ["type()", T("turini aniqlaş", "узнать тип", "get the type")]] },
    { pairs: [["7 // 2", "3"], ["7 % 2", "1"], ["2 ** 3", "8"], ["7 / 2", "3.5"], ["5 == 5", "True"], ["3 > 9", "False"]] },
    { pairs: [[T("N marta takrorla", "повторить N раз", "repeat N times"), "for i in range(N):"], [T("agar … bōlsa", "если … то", "if … then"), "if …:"], [T("doimo", "всегда", "forever"), "while True:"], [T("… de", "сказать …", "say …"), "print(…)"], [T("x ni 1 ga ōzgartir", "изменить x на 1", "change x by 1"), "x += 1"], [T("sōra va kut", "спросить и ждать", "ask and wait"), "input()"]] },
  ];

  GAMES.memory = (api, index, header) => {
    const level = MEMORY_LEVELS[index];
    header.append(api.el("p", "level-hint", T("Ikkita kartani oçing. Tuşunça va uning misoli juft bōlsa, ular oçiq qoladi.", "Открывайте по две карточки. Если понятие и пример совпали — они останутся открытыми.", "Flip two cards. If a concept matches its example, they stay open.")));
    const hud = api.el("div", "types-hud");
    const movesView = api.el("span", "");
    const pairsView = api.el("span", "");
    hud.append(movesView, pairsView);
    const grid = api.el("div", "memory-grid");
    api.stage.append(hud, grid);
    const cards = api.shuffle(level.pairs.flatMap(([a, b], pair) => [{ pair, text: a, kind: "a" }, { pair, text: b, kind: "b" }]));
    let open = [];
    let moves = 0;
    let found = 0;
    let lock = false;
    const renderHud = () => { movesView.textContent = `${S.moves}: ${moves}`; pairsView.textContent = `${S.pairs}: ${found} / ${level.pairs.length}`; };
    cards.forEach((card, i) => {
      const node = api.el("button", `memory-card kind-${card.kind}`);
      node.type = "button";
      node.setAttribute("aria-label", `${i + 1}`);
      node.innerHTML = `<span class="memory-inner"><span class="memory-front">?</span><span class="memory-back"><code></code></span></span>`;
      node.querySelector("code").textContent = card.text;
      node.addEventListener("click", async () => {
        if (lock || node.classList.contains("flipped")) return;
        node.classList.add("flipped");
        node.setAttribute("aria-label", card.text);
        open.push({ node, card });
        if (open.length < 2) return;
        moves += 1;
        const [first, second] = open;
        open = [];
        if (first.card.pair === second.card.pair) {
          found += 1;
          [first.node, second.node].forEach((n) => { n.classList.add("matched"); n.disabled = true; });
          renderHud();
          if (found === level.pairs.length) {
            const pairs = level.pairs.length;
            const stars = moves <= pairs + 3 ? 3 : moves <= pairs * 2 ? 2 : 1;
            setTimeout(() => api.finish(stars, `${S.moves}: ${moves}`), 600);
          }
        } else {
          lock = true;
          renderHud();
          [first.node, second.node].forEach((n) => bump(n, "nope"));
          await api.sleep(900);
          [first.node, second.node].forEach((n) => { n.classList.remove("flipped"); n.setAttribute("aria-label", "?"); });
          lock = false;
        }
      });
      grid.append(node);
    });
    renderHud();
  };

  // ================================================================ 3. ŞART DARVOZASI
  const GATES_LEVELS = [
    { cond: "x > 5", test: (x) => x > 5, values: [3, 8, 5, 10, 0, 6, -2, 7] },
    { cond: "x % 2 == 0", test: (x) => x % 2 === 0, values: [4, 7, 10, 13, 0, 22, 9, 16] },
    { cond: "x >= 10 and x <= 20", test: (x) => x >= 10 && x <= 20, values: [5, 10, 15, 20, 25, 9, 21, 18] },
    { cond: "x < 0 or x > 100", test: (x) => x < 0 || x > 100, values: [-5, 50, 101, 0, 100, -1, 200, 99] },
    { cond: "not (x == 3) and x % 3 == 0", test: (x) => x !== 3 && x % 3 === 0, values: [3, 6, 9, 4, 12, 0, 7, 15] },
  ];

  GAMES.gates = (api, index, header) => {
    const level = GATES_LEVELS[index];
    header.append(api.el("p", "level-hint", T("Har bir x uçun şart True yoki False ekanini tanlang. Vaqt çegaralangan! Klaviatura: ← True, → False.", "Для каждого x выберите, истинно ли условие. Время ограничено! Клавиши: ← True, → False.", "For each x, choose whether the condition is True or False. Time is limited! Keys: ← True, → False.")));
    const condView = api.el("div", "gate-cond");
    condView.innerHTML = `<code>if ${level.cond}:</code>`;
    const arena = api.el("div", "gate-arena");
    const value = api.el("div", "gate-value");
    const gate = api.el("div", "gate-door");
    gate.innerHTML = '<span class="gate-left"></span><span class="gate-right"></span>';
    const timer = api.el("div", "gate-timer");
    timer.append(api.el("span", ""));
    arena.append(gate, value, timer);
    const choices = api.el("div", "gate-choices");
    const yes = button(api, "← True", "button gate-true");
    const no = button(api, "False →", "button gate-false");
    choices.append(yes, no);
    const hud = api.el("div", "types-hud");
    const progress = api.el("span", "");
    const mistakesView = api.el("span", "");
    hud.append(progress, mistakesView);
    const msg = message(api);
    const start = button(api, `${T("Boşlaş", "Начать", "Start")} ▶`, "button button-primary types-start");
    api.stage.append(condView, hud, arena, choices, msg);
    arena.append(start);
    const queue = api.shuffle(level.values);
    let position = -1;
    let mistakes = 0;
    let waiting = false;
    let timeout = 0;
    let running = true;
    const renderHud = () => { progress.textContent = `${Math.max(0, position + 1)} / ${queue.length}`; mistakesView.textContent = `${S.mistakes}: ${mistakes}`; };
    function next() {
      position += 1;
      renderHud();
      if (position >= queue.length) {
        running = false;
        api.finish(mistakes > 4 ? 0 : byMistakes(mistakes), `${S.mistakes}: ${mistakes}`);
        return;
      }
      gate.className = "gate-door";
      value.textContent = `x = ${queue[position]}`;
      bump(value, "slide-in");
      timer.firstChild.style.animation = "none";
      void timer.offsetWidth;
      timer.firstChild.style.animation = "";
      timer.classList.remove("run"); void timer.offsetWidth; timer.classList.add("run");
      waiting = true;
      clearTimeout(timeout);
      timeout = setTimeout(() => answer(null), 6000);
    }
    function answer(choice) {
      if (!waiting || !running) return;
      waiting = false;
      clearTimeout(timeout);
      timer.classList.remove("run");
      const x = queue[position];
      const truth = level.test(x);
      const right = choice === truth;
      gate.classList.add(truth ? "open" : "closed");
      if (!right) mistakes += 1;
      renderHud();
      const reason = `x = ${x} → ${level.cond} → ${truth ? "True" : "False"}`;
      say(msg, `${right ? S.correct : choice === null ? "⏰" : S.wrong}  ${reason}`, right ? "success" : "error");
      setTimeout(next, right ? 900 : 2000);
    }
    yes.addEventListener("click", () => answer(true));
    no.addEventListener("click", () => answer(false));
    const onKey = (event) => {
      if (event.key === "ArrowLeft") answer(true);
      if (event.key === "ArrowRight") answer(false);
    };
    document.addEventListener("keydown", onKey);
    start.addEventListener("click", () => { start.remove(); next(); });
    renderHud();
    api.setCleanup(() => { running = false; clearTimeout(timeout); document.removeEventListener("keydown", onKey); });
  };

  // ================================================================ 4. SIKL USTASI (range)
  const RANGE_LEVELS = [
    { target: [0, 1, 2, 3, 4] },
    { target: [1, 2, 3, 4, 5, 6] },
    { target: [2, 4, 6, 8, 10] },
    { target: [10, 9, 8, 7, 6, 5, 4, 3, 2, 1] },
    { target: [5, 10, 15, 20, 25, 30] },
    { target: [20, 17, 14, 11, 8, 5] },
  ];
  const pyRange = (a, b, c) => {
    const out = [];
    if (!c) return null;
    for (let v = a; c > 0 ? v < b : v > b; v += c) { out.push(v); if (out.length > 60) break; }
    return out;
  };

  GAMES.range = (api, index, header) => {
    const level = RANGE_LEVELS[index];
    header.append(api.el("p", "level-hint", T("start, stop va step qiymatlarini tanlang: range() aynan namunadagi sonlarni bersin. Eslatma: stop qiymatining ōzi kirmaydi!", "Подберите start, stop и step так, чтобы range() дал ровно числа из образца. Помните: само значение stop не входит!", "Choose start, stop, and step so that range() gives exactly the target numbers. Remember: stop itself is not included!")));
    const target = api.el("div", "range-target");
    target.innerHTML = `<strong>${T("Namuna", "Образец", "Target")}:</strong> ${level.target.map((v) => `<span class="range-cell used">${v}</span>`).join("")}`;
    const controls = api.el("div", "range-controls");
    const make = (name, value) => `<label><code>${name}</code><button type="button" data-dec="${name}">−</button><input type="number" value="${value}" data-param="${name}" aria-label="${name}"><button type="button" data-inc="${name}">+</button></label>`;
    controls.innerHTML = make("start", 0) + make("stop", 3) + make("step", 1);
    const code = api.el("pre", "robot-code");
    const result = api.el("div", "range-result");
    const msg = message(api);
    const checkBtn = button(api, S.check);
    const actions = api.el("div", "runner-actions");
    actions.append(checkBtn);
    api.stage.append(target, controls, code, result, actions, msg);
    let attempts = 0;
    const get = (name) => Math.trunc(Number(controls.querySelector(`[data-param="${name}"]`).value) || 0);
    function update() {
      const [a, b, c] = ["start", "stop", "step"].map(get);
      code.textContent = `for i in range(${a}, ${b}, ${c}):\n    print(i)`;
      const values = pyRange(a, b, c);
      result.innerHTML = values === null
        ? `<span class="w-message error">ValueError: step = 0</span>`
        : values.length ? values.slice(0, 30).map((v, i) => `<span class="range-cell ${level.target[i] === v ? "used" : "bad"}">${v}</span>`).join("") + (values.length > 30 ? " …" : "")
          : `<span class="muted">${T("(heç narsa çiqmaydi)", "(ничего не выведется)", "(nothing is printed)")}</span>`;
    }
    controls.addEventListener("input", update);
    controls.addEventListener("click", (event) => {
      const target2 = event.target.closest("[data-inc], [data-dec]");
      if (!target2) return;
      const name = target2.dataset.inc || target2.dataset.dec;
      const input = controls.querySelector(`[data-param="${name}"]`);
      input.value = Number(input.value) + (target2.dataset.inc ? 1 : -1);
      update();
    });
    checkBtn.addEventListener("click", () => {
      attempts += 1;
      const values = pyRange(...["start", "stop", "step"].map(get));
      const ok = values && values.length === level.target.length && values.every((v, i) => v === level.target[i]);
      if (ok) {
        say(msg, S.correct, "success");
        setTimeout(() => api.finish(byMistakes(attempts - 1), code.textContent.split("\n")[0]), 500);
      } else {
        say(msg, S.tryAgain, "error");
        bump(result, "shake");
      }
    });
    update();
  };

  // ================================================================ 5. INDEKS OVÇISI
  const FRUITS = {
    icons: ["🍎", "🍐", "🍇", "🍌", "🍒"],
    words: T(["olma", "nok", "uzum", "banan", "olça"], ["яблоко", "груша", "виноград", "банан", "вишня"], ["apple", "pear", "grape", "banana", "cherry"]),
  };
  const INDEX_LEVELS = [
    { questions: [["a[0]", 0], ["a[3]", 3], ["a[1]", 1], ["a[4]", 4]] },
    { questions: [["a[-1]", 4], ["a[-3]", 2], ["a[-2]", 3], ["a[-5]", 0]] },
    { setup: "i = 2", questions: [["a[i]", 2], ["a[i + 1]", 3], ["a[i - 2]", 0], ["a[i * 2]", 4]] },
    { questions: [["a[len(a) - 1]", 4], ["a[len(a) // 2]", 2], ["a[len(a) - 4]", 1], ["a[5 - len(a)]", 0]] },
    { setup: "b = a[1:4]", questions: [["b[0]", 1], ["b[-1]", 3], ["b[1]", 2], ["a[2:][0]", 2]] },
    { questions: [["a[5]", "error"], ["a[-6]", "error"], ["a[2]", 2], ["a[-0]", 0]] },
  ];

  GAMES.index = (api, index, header) => {
    const level = INDEX_LEVELS[index];
    header.append(api.el("p", "level-hint", T("Kod rōyxatning qaysi elementini oladi? Katakni bosing. Agar bunday element bōlmasa — IndexError tugmasini bosing.", "Какой элемент списка берёт код? Нажмите на ячейку. Если такого элемента нет — нажмите IndexError.", "Which element does the code pick? Click the cell. If there is no such element, press IndexError.")));
    const listCode = api.el("pre", "robot-code");
    listCode.textContent = `a = [${FRUITS.words.map((w) => `"${w}"`).join(", ")}]${level.setup ? `\n${level.setup}` : ""}`;
    const question = api.el("div", "index-question");
    const cells = api.el("div", "list-cells index-cells");
    FRUITS.words.forEach((word, i) => {
      const cell = api.el("button", "list-cell index-cell");
      cell.type = "button";
      cell.dataset.i = i;
      cell.innerHTML = `<span class="idx">${i}</span><span class="val">${FRUITS.icons[i]}<small>${word}</small></span><span class="idx neg">${i - 5}</span>`;
      cells.append(cell);
    });
    const errorBtn = button(api, "IndexError 💥", "button button-secondary index-error");
    errorBtn.dataset.i = "error";
    const hud = api.el("div", "types-hud");
    const progress = api.el("span", "");
    const mistakesView = api.el("span", "");
    hud.append(progress, mistakesView);
    const msg = message(api);
    api.stage.append(listCode, hud, question, cells, errorBtn, msg);
    let position = 0;
    let mistakes = 0;
    let locked = false;
    function show() {
      progress.textContent = `${position + 1} / ${level.questions.length}`;
      mistakesView.textContent = `${S.mistakes}: ${mistakes}`;
      question.innerHTML = `<code>print(${level.questions[position][0]})</code>`;
      bump(question, "slide-in");
      cells.querySelectorAll(".picked, .wrong-pick").forEach((node) => node.classList.remove("picked", "wrong-pick"));
    }
    async function pick(target) {
      if (locked) return;
      const [expr, answer] = level.questions[position];
      const chosen = target.dataset.i === "error" ? "error" : Number(target.dataset.i);
      if (chosen === answer) {
        locked = true;
        target.classList.add("picked");
        say(msg, `${S.correct} ${expr} → ${answer === "error" ? "IndexError" : `"${FRUITS.words[answer]}"`}`, "success");
        await api.sleep(900);
        locked = false;
        position += 1;
        if (position >= level.questions.length) { api.finish(byMistakes(mistakes), `${S.mistakes}: ${mistakes}`); return; }
        show();
      } else {
        mistakes += 1;
        mistakesView.textContent = `${S.mistakes}: ${mistakes}`;
        target.classList.add("wrong-pick");
        bump(target, "shake");
        say(msg, S.tryAgain, "error");
      }
    }
    cells.addEventListener("click", (event) => { const cell = event.target.closest(".index-cell"); if (cell) pick(cell); });
    errorBtn.addEventListener("click", () => pick(errorBtn));
    show();
  };

  // ================================================================ 6. FUNKSIYANI TOP
  const FUNCS_LEVELS = [
    { sig: "f(x)", examples: [["2", "4"], ["5", "10"], ["0", "0"]], options: ["return x * 2", "return x + 2", "return x * x", "return x - 2"], answer: 0 },
    { sig: "f(x)", examples: [["3", "9"], ["4", "16"], ["10", "100"]], options: ["return x * 3", "return x * x", "return x + 6", "return x ** 3"], answer: 1 },
    { sig: "f(x)", examples: [["7", "1"], ["8", "0"], ["13", "1"]], options: ["return x // 2", "return x - 6", "return x % 3", "return x % 2"], answer: 3 },
    { sig: "f(x)", examples: [["4", "True"], ["7", "False"], ["10", "True"]], options: ["return x > 5", "return x % 2 == 0", "return x < 8", "return x == 4"], answer: 1 },
    { sig: "f(a, b)", examples: [["2, 3", "6"], ["4, 5", "20"], ["1, 7", "7"]], options: ["return a + b + 1", "return a + b", "return a * b", "return b * 2"], answer: 2 },
    { sig: "f(s)", examples: [['"hi"', '"hihi"'], ['"ok"', '"okok"'], ['"a"', '"aa"']], options: ["return s + s[0]", "return s.upper()", 'return s + "!"', "return s * 2"], answer: 3 },
  ];

  GAMES.funcs = (api, index, header) => {
    const level = FUNCS_LEVELS[index];
    header.append(api.el("p", "level-hint", T("Maşinaga qiymat kirib, natija çiqmoqda. Içida qaysi funksiya yaşiringan?", "В машину входят значения, выходят результаты. Какая функция спрятана внутри?", "Values go into the machine and results come out. Which function is hidden inside?")));
    const machine = api.el("div", "funcs-machine");
    machine.innerHTML = `<div class="funcs-box"><span class="gear g1">⚙️</span><span class="gear g2">⚙️</span><code>def ${level.sig}: ???</code></div>`;
    const table = api.el("div", "funcs-table");
    table.innerHTML = level.examples.map(([input, out], i) => `<div class="funcs-row" style="--i:${i}"><code>${level.sig.split("(")[0]}(${input})</code><span>→</span><code class="funcs-out">${out}</code><span class="funcs-mark" data-mark="${i}"></span></div>`).join("");
    const options = api.el("div", "funcs-options");
    const msg = message(api);
    api.stage.append(machine, table, options, msg);
    let attempts = 0;
    let done = false;
    level.options.forEach((option, i) => {
      const node = api.el("button", "trace-option");
      node.type = "button";
      node.append(api.el("pre", "", `def ${level.sig}:\n    ${option}`));
      node.addEventListener("click", async () => {
        if (done) return;
        attempts += 1;
        if (i === level.answer) {
          done = true;
          node.classList.add("correct");
          options.querySelectorAll("button").forEach((b) => { b.disabled = true; });
          machine.querySelector("code").textContent = `def ${level.sig}: ${option}`;
          machine.classList.add("working");
          for (let k = 0; k < level.examples.length; k += 1) {
            await api.sleep(450);
            table.querySelector(`[data-mark="${k}"]`).textContent = "✓";
          }
          machine.classList.remove("working");
          say(msg, S.correct, "success");
          setTimeout(() => api.finish(byMistakes(attempts - 1), option), 500);
        } else {
          node.classList.add("wrong");
          node.disabled = true;
          say(msg, T("Bu funksiya hamma misolga mos kelmaydi. Har bir qatorni tekşirib kōring.", "Эта функция подходит не ко всем примерам. Проверьте каждую строку.", "This function doesn’t match every example. Check each row."), "error");
        }
      });
      options.append(node);
    });
  };

  // ================================================================ 7. KROSSVORD
  const CROSSWORD_LEVELS = [
    { words: T(
      [["ALGORITM", "Masalani yeçiş uçun aniq qadamlar ketma-ketligi"], ["DASTUR", "Kompyuter tuşunadigan tilda yozilgan algoritm"], ["PYTHON", "Uşbu qōllanmadagi asosiy dasturlaş tili"], ["PRINT", "Ekranga matn çiqaruvçi funksiya"], ["IZOH", "# belgisidan keyin yoziladigan, bajarilmaydigan matn"], ["XATO", "Dasturdagi notōḡri joy (bag)"]],
      [["АЛГОРИТМ", "Точная последовательность шагов для решения задачи"], ["ПРОГРАММА", "Алгоритм, записанный на языке программирования"], ["КОМАНДА", "Одно указание для компьютера"], ["ВЫВОД", "То, что показывает на экране print()"], ["КОММЕНТАРИЙ", "Текст после знака #, который не выполняется"], ["ОШИБКА", "Неправильное место в программе (баг)"]],
      [["ALGORITHM", "An exact sequence of steps to solve a problem"], ["PROGRAM", "An algorithm written in a programming language"], ["PYTHON", "The main language in this book"], ["PRINT", "The function that shows text on the screen"], ["COMMENT", "Text after # that is not executed"], ["BUG", "A mistake in a program"]]) },
    { words: T(
      [["QIYMAT", "Ōzgaruvçida saqlanadigan narsa"], ["BUTUN", "int turi — … son"], ["MATN", "str turi qanday ma’lumot?"], ["MANTIQIY", "bool turi — … qiymat"], ["INPUT", "Foydalanuvçidan ma’lumot oluvçi funksiya"], ["TUR", "int, float, str — bular ma’lumot …i"]],
      [["ПЕРЕМЕННАЯ", "Именованная коробка в памяти"], ["ЗНАЧЕНИЕ", "То, что хранится в переменной"], ["СТРОКА", "Тип str"], ["ЦЕЛОЕ", "Тип int — … число"], ["ВВОД", "Что делает функция input()"], ["ТИП", "int, float и str — это … данных"]],
      [["VARIABLE", "A named box in memory"], ["VALUE", "What a variable stores"], ["STRING", "The str type"], ["INTEGER", "The int type"], ["INPUT", "The function that reads what the user types"], ["FLOAT", "The type for numbers with a decimal point"]]) },
    { words: T(
      [["ŞART", "if dan keyin yoziladigan tekşiruv"], ["SIKL", "Takrorlanuvçi jarayon"], ["RANGE", "Sonlar ketma-ketligini beruvçi funksiya"], ["WHILE", "Şart rost ekan takrorlovçi sikl"], ["ELSE", "“Aks holda” degan kalit sōz"], ["BREAK", "Sikldan darhol çiqiş buyruḡi"]],
      [["УСЛОВИЕ", "Проверка, которая пишется после if"], ["ЦИКЛ", "Повторяющийся процесс"], ["ИСТИНА", "Значение True по-русски"], ["ЛОЖЬ", "Значение False по-русски"], ["ОТСТУП", "4 пробела в начале строки внутри блока"], ["ПОВТОР", "Каждое выполнение тела цикла"]],
      [["CONDITION", "The check written after if"], ["LOOP", "A repeating process"], ["RANGE", "The function that gives a sequence of numbers"], ["WHILE", "A loop that repeats while a condition is true"], ["ELSE", "The keyword meaning “otherwise”"], ["BREAK", "The command that exits a loop at once"]]) },
    { words: T(
      [["INDEKS", "Element tartib raqami (0 dan boşlanadi)"], ["FUNKSIYA", "def bilan yaratiladigan kod bōlagi"], ["PARAMETR", "Funksiya qavsidagi nom"], ["RETURN", "Natijani qaytaruvçi kalit sōz"], ["APPEND", "Rōyxat oxiriga qōşuvçi metod"], ["MODUL", "random va turtle — bular …"]],
      [["ИНДЕКС", "Порядковый номер элемента (с 0)"], ["ФУНКЦИЯ", "Блок кода, создаваемый через def"], ["ПАРАМЕТР", "Имя в скобках функции"], ["СПИСОК", "Тип list"], ["МОДУЛЬ", "random и turtle — это …и"], ["АРГУМЕНТ", "Значение, которое передают функции"]],
      [["INDEX", "The position number of an element (from 0)"], ["FUNCTION", "A block of code created with def"], ["PARAMETER", "A name in a function’s brackets"], ["RETURN", "The keyword that gives back a result"], ["APPEND", "The method that adds to the end of a list"], ["MODULE", "random and turtle are examples of a …"]]) },
    { words: T(
      [["TOŞBAQA", "turtle sōzining tarjimasi"], ["FORWARD", "Oldinga yuriş buyruḡi"], ["BURÇAK", "left(90) dagi 90 — bu …"], ["KVADRAT", "4 ta teng tomon va 90° buriliş"], ["SCRATCH", "Bloklar bilan dasturlaş muhiti"], ["RANDOM", "Tasodifiy sonlar moduli"]],
      [["ЧЕРЕПАХА", "Перевод слова turtle"], ["УГОЛ", "90 в left(90) — это …"], ["КВАДРАТ", "4 равные стороны и повороты на 90°"], ["КРУГ", "Фигура, которую рисует circle()"], ["БЛОК", "Элемент программы в Scratch"], ["СЛУЧАЙНОЕ", "random.randint даёт … число"]],
      [["TURTLE", "The Python module for drawing"], ["FORWARD", "The command to move ahead"], ["ANGLE", "The 90 in left(90) is an …"], ["SQUARE", "4 equal sides and 90° turns"], ["SCRATCH", "A block-based coding environment"], ["RANDOM", "The module for random numbers"]]) },
  ];

  function buildCrossword(words) {
    // Har xil tartibda joylab kōramiz va eng kōp sōz siḡgan, eng ixçam variantni olamiz
    let best = null;
    for (let attempt = 0; attempt < 80; attempt += 1) {
      const order = attempt === 0 ? [...words].sort((a, b) => b[0].length - a[0].length) : [...words].sort(() => Math.random() - 0.5);
      const cells = new Map();
      const placed = [];
      const key = (x, y) => `${x},${y}`;
      const canPlace = (word, x, y, dir) => {
        const dx = dir === "across" ? 1 : 0;
        const dy = dir === "down" ? 1 : 0;
        if (cells.has(key(x - dx, y - dy)) || cells.has(key(x + dx * word.length, y + dy * word.length))) return -1;
        let crossings = 0;
        for (let i = 0; i < word.length; i += 1) {
          const cx = x + dx * i;
          const cy = y + dy * i;
          const existing = cells.get(key(cx, cy));
          if (existing) {
            if (existing.letter !== word[i] || existing.dirs.has(dir)) return -1;
            crossings += 1;
          } else if (cells.has(key(cx + dy, cy + dx)) || cells.has(key(cx - dy, cy - dx))) {
            return -1;
          }
        }
        return crossings;
      };
      const put = (word, clue, x, y, dir) => {
        const dx = dir === "across" ? 1 : 0;
        const dy = dir === "down" ? 1 : 0;
        for (let i = 0; i < word.length; i += 1) {
          const k = key(x + dx * i, y + dy * i);
          const cell = cells.get(k) || { letter: word[i], dirs: new Set() };
          cell.dirs.add(dir);
          cells.set(k, cell);
        }
        placed.push({ word, clue, x, y, dir });
      };
      order.forEach(([word, clue], n) => {
        if (n === 0) { put(word, clue, 0, 0, "across"); return; }
        const options = [];
        placed.forEach((other) => {
          for (let i = 0; i < other.word.length; i += 1) {
            for (let j = 0; j < word.length; j += 1) {
              if (other.word[i] !== word[j]) continue;
              const dir = other.dir === "across" ? "down" : "across";
              const ox = other.x + (other.dir === "across" ? i : 0);
              const oy = other.y + (other.dir === "down" ? i : 0);
              const x = ox - (dir === "across" ? j : 0);
              const y = oy - (dir === "down" ? j : 0);
              const score = canPlace(word, x, y, dir);
              if (score > 0) options.push({ x, y, dir, score });
            }
          }
        });
        if (options.length) {
          options.sort((a, b) => b.score - a.score || Math.random() - 0.5);
          put(word, clue, options[0].x, options[0].y, options[0].dir);
        }
      });
      const xs = [...cells.keys()].map((k) => Number(k.split(",")[0]));
      const ys = [...cells.keys()].map((k) => Number(k.split(",")[1]));
      const area = (Math.max(...xs) - Math.min(...xs) + 1) * (Math.max(...ys) - Math.min(...ys) + 1);
      const score = placed.length * 10000 - area;
      if (!best || score > best.score) best = { score, placed, cells, minX: Math.min(...xs), minY: Math.min(...ys), width: Math.max(...xs) - Math.min(...xs) + 1, height: Math.max(...ys) - Math.min(...ys) + 1 };
      if (placed.length === words.length && attempt > 20) break;
    }
    return best;
  }

  GAMES.crossword = (api, index, header) => {
    const level = CROSSWORD_LEVELS[index];
    header.append(api.el("p", "level-hint", T("Katakni bosing va javobni yozing. Savolni bossangiz, sōz belgilanadi.", "Нажмите на клетку и впишите ответ. Нажмите на вопрос — слово подсветится.", "Click a cell and type the answer. Click a clue to highlight its word.")));
    const layout = build();
    function build() {
      const data = buildCrossword(level.words);
      const wrap = api.el("div", "cross-layout");
      const grid = api.el("div", "cross-grid");
      grid.style.setProperty("--cols", data.width);
      const inputs = new Map();
      const starts = {};
      const sorted = [...data.placed].sort((a, b) => a.y - b.y || a.x - b.x);
      let number = 0;
      sorted.forEach((entry) => {
        const k = `${entry.x},${entry.y}`;
        if (!starts[k]) { number += 1; starts[k] = number; }
        entry.number = starts[k];
      });
      for (let y = data.minY; y < data.minY + data.height; y += 1) {
        for (let x = data.minX; x < data.minX + data.width; x += 1) {
          const cell = data.cells.get(`${x},${y}`);
          const box = api.el("div", cell ? "cross-cell" : "cross-cell empty");
          if (cell) {
            if (starts[`${x},${y}`]) box.append(api.el("span", "cross-num", String(starts[`${x},${y}`])));
            const input = api.el("input", "");
            input.maxLength = 1;
            input.autocomplete = "off";
            input.setAttribute("aria-label", `${x - data.minX + 1}:${y - data.minY + 1}`);
            input.dataset.answer = cell.letter;
            input.dataset.key = `${x},${y}`;
            box.append(input);
            inputs.set(`${x},${y}`, input);
          }
          grid.append(box);
        }
      }
      const clues = api.el("div", "cross-clues");
      [["across", T("Gorizontal →", "По горизонтали →", "Across →")], ["down", T("Vertikal ↓", "По вертикали ↓", "Down ↓")]].forEach(([dir, title]) => {
        const block = api.el("div", "");
        block.append(api.el("strong", "", title));
        const list = api.el("ol", "");
        sorted.filter((entry) => entry.dir === dir).forEach((entry) => {
          const li = api.el("li", "cross-clue");
          li.value = entry.number;
          li.textContent = `${entry.clue} (${entry.word.length})`;
          li.tabIndex = 0;
          li.addEventListener("click", () => select(entry, true));
          li.addEventListener("keydown", (event) => { if (event.key === "Enter") select(entry, true); });
          entry.clueNode = li;
          list.append(li);
        });
        block.append(list);
        clues.append(block);
      });
      wrap.append(grid, clues);
      const msg = message(api);
      const actions = api.el("div", "runner-actions");
      const hintBtn = button(api, S.hint, "button button-secondary");
      actions.append(hintBtn);
      api.stage.append(wrap, actions, msg);

      let active = null;
      let hints = 0;
      const keysOf = (entry) => Array.from({ length: entry.word.length }, (_, i) => `${entry.x + (entry.dir === "across" ? i : 0)},${entry.y + (entry.dir === "down" ? i : 0)}`);
      function select(entry, focus) {
        active = entry;
        grid.querySelectorAll(".hl").forEach((node) => node.classList.remove("hl"));
        clues.querySelectorAll(".active").forEach((node) => node.classList.remove("active"));
        keysOf(entry).forEach((k) => inputs.get(k).parentElement.classList.add("hl"));
        entry.clueNode.classList.add("active");
        if (focus) {
          const empty = keysOf(entry).map((k) => inputs.get(k)).find((input) => !input.value) || inputs.get(keysOf(entry)[0]);
          empty.focus();
        }
      }
      const entriesAt = (k) => data.placed.filter((entry) => keysOf(entry).includes(k));
      function checkWords() {
        let all = true;
        data.placed.forEach((entry) => {
          const ok = keysOf(entry).every((k) => inputs.get(k).value.toUpperCase() === inputs.get(k).dataset.answer);
          entry.clueNode.classList.toggle("solved", ok);
          if (ok) keysOf(entry).forEach((k) => inputs.get(k).parentElement.classList.add("ok"));
          all &&= ok;
        });
        if (all) {
          say(msg, S.correct, "success");
          inputs.forEach((input) => { input.readOnly = true; });
          setTimeout(() => api.finish(hints === 0 ? 3 : hints <= 2 ? 2 : 1, data.placed.map((e) => e.word).join(", ")), 700);
        }
      }
      inputs.forEach((input, k) => {
        input.addEventListener("focus", () => {
          const options = entriesAt(k);
          if (!active || !options.includes(active)) select(options[0], false);
        });
        input.addEventListener("click", () => {
          const options = entriesAt(k);
          if (options.length > 1 && active && options.includes(active)) select(options.find((entry) => entry !== active), false);
        });
        input.addEventListener("input", () => {
          input.value = input.value.slice(-1).toUpperCase();
          input.parentElement.classList.remove("ok", "bad");
          if (input.value && active) {
            const keys = keysOf(active);
            const nextKey = keys[keys.indexOf(k) + 1];
            if (nextKey) inputs.get(nextKey).focus();
          }
          checkWords();
        });
        input.addEventListener("keydown", (event) => {
          if (event.key === "Backspace" && !input.value && active) {
            const keys = keysOf(active);
            const prevKey = keys[keys.indexOf(k) - 1];
            if (prevKey) { event.preventDefault(); inputs.get(prevKey).focus(); inputs.get(prevKey).value = ""; }
          }
        });
      });
      hintBtn.addEventListener("click", () => {
        const target = active || data.placed[0];
        const empty = keysOf(target).map((k) => inputs.get(k)).find((input) => input.value.toUpperCase() !== input.dataset.answer);
        if (!empty) return;
        hints += 1;
        empty.value = empty.dataset.answer;
        empty.parentElement.classList.add("hinted");
        checkWords();
      });
      select(sorted[0], false);
      return wrap;
    }
    return layout;
  };

  // ================================================================ 8. SŌZ QIDIRIŞ
  const KEYWORDS = {
    PRINT: T("ekranga çiqariş", "вывод на экран", "show on screen"), INPUT: T("kiritiş", "ввод", "read input"),
    WHILE: T("… ekan takrorla", "пока … повторяй", "repeat while …"), RANGE: T("sonlar ketma-ketligi", "ряд чисел", "number sequence"),
    DEF: T("funksiya yaratiş", "создать функцию", "define a function"), RETURN: T("natija qaytariş", "вернуть результат", "give back a result"),
    IF: T("agar", "если", "if"), ELSE: T("aks holda", "иначе", "otherwise"), FOR: T("har biri uçun", "для каждого", "for each"),
    TRUE: T("rost", "истина", "true"), FALSE: T("yolḡon", "ложь", "false"), LIST: T("rōyxat", "список", "list"),
    BREAK: T("sikldan çiqiş", "выход из цикла", "exit a loop"), IMPORT: T("modul ulaş", "подключить модуль", "load a module"),
    LEN: T("uzunlik", "длина", "length"), INT: T("butun son", "целое число", "whole number"), STR: T("matn", "строка", "text"),
    FLOAT: T("kasr son", "дробное число", "decimal number"), CLASS: T("sinf (OOP)", "класс (ООП)", "class (OOP)"),
    NONE: T("heç narsa", "ничего", "nothing"), ELIF: T("aks holda agar", "иначе если", "else if"), AND: T("va", "и", "and"),
    NOT: T("emas", "не", "not"), CONTINUE: T("keyingi aylaniş", "следующий шаг цикла", "next loop pass"),
  };
  const WORDSEARCH_LEVELS = [
    { size: 8, dirs: [[1, 0], [0, 1]], words: ["PRINT", "INPUT", "IF", "FOR", "LEN", "INT"] },
    { size: 9, dirs: [[1, 0], [0, 1], [-1, 0], [0, -1]], words: ["WHILE", "RANGE", "ELSE", "TRUE", "FALSE", "STR", "DEF"] },
    { size: 10, dirs: [[1, 0], [0, 1], [1, 1], [-1, 0]], words: ["RETURN", "IMPORT", "BREAK", "LIST", "FLOAT", "NONE", "ELIF"] },
    { size: 11, dirs: [[1, 0], [0, 1], [1, 1], [-1, 0], [0, -1], [-1, -1], [1, -1], [-1, 1]], words: ["CONTINUE", "CLASS", "RETURN", "WHILE", "AND", "NOT", "PRINT", "RANGE"] },
  ];

  function buildWordsearch(level) {
    for (let attempt = 0; attempt < 200; attempt += 1) {
      const grid = Array.from({ length: level.size }, () => Array(level.size).fill(""));
      const placed = [];
      let ok = true;
      for (const word of [...level.words].sort((a, b) => b.length - a.length)) {
        let done = false;
        for (let tries = 0; tries < 150 && !done; tries += 1) {
          const [dx, dy] = level.dirs[Math.floor(Math.random() * level.dirs.length)];
          const x = Math.floor(Math.random() * level.size);
          const y = Math.floor(Math.random() * level.size);
          const ex = x + dx * (word.length - 1);
          const ey = y + dy * (word.length - 1);
          if (ex < 0 || ey < 0 || ex >= level.size || ey >= level.size) continue;
          let fits = true;
          for (let i = 0; i < word.length; i += 1) {
            const ch = grid[y + dy * i][x + dx * i];
            if (ch && ch !== word[i]) { fits = false; break; }
          }
          if (!fits) continue;
          for (let i = 0; i < word.length; i += 1) grid[y + dy * i][x + dx * i] = word[i];
          placed.push({ word, x, y, dx, dy });
          done = true;
        }
        if (!done) { ok = false; break; }
      }
      if (!ok) continue;
      const letters = "ABCDEFGHIJKLMNOPRSTUVWXYZ";
      grid.forEach((row) => row.forEach((ch, x) => { if (!ch) row[x] = letters[Math.floor(Math.random() * letters.length)]; }));
      return { grid, placed };
    }
    return null;
  }

  GAMES.wordsearch = (api, index, header) => {
    const level = WORDSEARCH_LEVELS[index];
    header.append(api.el("p", "level-hint", T("Sōzning birinçi harfini, keyin oxirgi harfini bosing. Sōzlar tōḡri çiziqda joylaşgan.", "Нажмите на первую букву слова, затем на последнюю. Слова расположены по прямой.", "Click the first letter of a word, then the last one. Words lie in straight lines.")));
    const data = buildWordsearch(level);
    const layout = api.el("div", "ws-layout");
    const grid = api.el("div", "ws-grid");
    grid.style.setProperty("--size", level.size);
    const cells = [];
    data.grid.forEach((row, y) => row.forEach((ch, x) => {
      const cell = api.el("button", "ws-cell", ch);
      cell.type = "button";
      cell.dataset.x = x;
      cell.dataset.y = y;
      cells.push(cell);
      grid.append(cell);
    }));
    const list = api.el("ul", "ws-words");
    level.words.forEach((word) => {
      const li = api.el("li", "");
      li.dataset.word = word;
      li.innerHTML = `<code>${word.toLowerCase()}</code><small>${KEYWORDS[word] || ""}</small>`;
      list.append(li);
    });
    layout.append(grid, list);
    const msg = message(api);
    const actions = api.el("div", "runner-actions");
    const hintBtn = button(api, S.hint, "button button-secondary");
    actions.append(hintBtn);
    api.stage.append(layout, actions, msg);
    const cellAt = (x, y) => cells[y * level.size + x];
    const found = new Set();
    let first = null;
    let hints = 0;
    let colorIndex = 0;
    grid.addEventListener("click", (event) => {
      const cell = event.target.closest(".ws-cell");
      if (!cell) return;
      if (!first) { first = cell; cell.classList.add("start"); return; }
      const [x1, y1, x2, y2] = [first.dataset.x, first.dataset.y, cell.dataset.x, cell.dataset.y].map(Number);
      first.classList.remove("start");
      first = null;
      const dx = Math.sign(x2 - x1);
      const dy = Math.sign(y2 - y1);
      const length = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1)) + 1;
      if (!(x1 === x2 || y1 === y2 || Math.abs(x2 - x1) === Math.abs(y2 - y1))) { say(msg, S.tryAgain, "error"); return; }
      let text = "";
      const path = [];
      for (let i = 0; i < length; i += 1) { const c = cellAt(x1 + dx * i, y1 + dy * i); path.push(c); text += c.textContent; }
      const word = level.words.find((w) => !found.has(w) && (w === text || w === [...text].reverse().join("")));
      if (!word) { path.forEach((c) => bump(c, "nope")); say(msg, S.tryAgain, "error"); return; }
      found.add(word);
      colorIndex += 1;
      path.forEach((c, i) => { c.classList.add("found", `c${colorIndex % 6}`); c.style.setProperty("--d", `${i * 40}ms`); });
      list.querySelector(`[data-word="${word}"]`).classList.add("done");
      say(msg, `${S.correct} ${word.toLowerCase()} — ${KEYWORDS[word] || ""}`, "success");
      if (found.size === level.words.length) setTimeout(() => api.finish(hints === 0 ? 3 : hints <= 2 ? 2 : 1, level.words.join(", ").toLowerCase()), 700);
    });
    hintBtn.addEventListener("click", () => {
      const missing = data.placed.find((entry) => !found.has(entry.word));
      if (!missing) return;
      hints += 1;
      bump(cellAt(missing.x, missing.y), "hint-flash");
    });
  };

  // ================================================================ 9. LUḠAT KALITI (dict va set)
  // Har bir savol: [ifoda, tōḡri javob, [notōḡri variantlar]]
  const DICT_LEVELS = [
    { setup: 'd = {"Ali": 12, "Laylo": 11, "Sardor": 13}', questions: [['d["Laylo"]', "11", ["12", '"Laylo"', "KeyError"]], ["len(d)", "3", ["6", "2", "36"]], ['d["Sardor"] + 1', "14", ["13", '"Sardor1"', "KeyError"]], ['d["Olim"]', "KeyError", ["None", "0", '""']]] },
    { setup: 'd = {"Ali": 12, "Laylo": 11, "Sardor": 13}', questions: [['d.get("Olim")', "None", ["KeyError", "0", "False"]], ['d.get("Olim", 0)', "0", ["None", "KeyError", '"Olim"']], ['"Ali" in d', "True", ["False", "12", "KeyError"]], ["12 in d", "False", ["True", '"Ali"', "1"]]] },
    { setup: 'd = {"Ali": 12, "Laylo": 11, "Sardor": 13}\nd["Ali"] = 15\nd["Olim"] = 10', questions: [['d["Ali"]', "15", ["12", "27", "[12, 15]"]], ["len(d)", "4", ["3", "5", "2"]], ["list(d)[-1]", '"Olim"', ['"Sardor"', "10", '"Ali"']], ["sum(d.values())", "49", ["46", "4", "TypeError"]]] },
    { setup: "a = {1, 2, 3, 4}\nb = {3, 4, 5}", questions: [["a & b", "{3, 4}", ["{1, 2, 3, 4, 5}", "{1, 2}", "{5}"]], ["a | b", "{1, 2, 3, 4, 5}", ["{3, 4}", "{1, 2, 3, 4, 3, 4, 5}", "{1, 2, 5}"]], ["a - b", "{1, 2}", ["{5}", "{1, 2, 5}", "{3, 4}"]], ["len(a | b)", "5", ["7", "2", "4"]]] },
    { setup: 's = set([1, 1, 2, 2, 3])\nm = {"a": [1, 2], "b": [3]}', questions: [["len(s)", "3", ["5", "2", "6"]], ['m["a"][1]', "2", ["1", "[1, 2]", "KeyError"]], ['len(m["a"] + m["b"])', "3", ["2", "5", "TypeError"]], ["4 in s", "False", ["True", "None", "KeyError"]]] },
  ];

  GAMES.dict = (api, index, header) => {
    const level = DICT_LEVELS[index];
    header.append(api.el("p", "level-hint", T("Kod nima çiqaradi? Tōḡri javobni tanlang. Kalit topilmasa — KeyError bōladi!", "Что выведет код? Выберите правильный ответ. Если ключа нет — будет KeyError!", "What does the code print? Pick the right answer. A missing key raises KeyError!")));
    const code = api.el("pre", "robot-code");
    code.textContent = level.setup;
    const hud = api.el("div", "types-hud");
    const progress = api.el("span", "");
    const mistakesView = api.el("span", "");
    hud.append(progress, mistakesView);
    const question = api.el("div", "index-question");
    const options = api.el("div", "dict-options");
    const msg = message(api);
    api.stage.append(code, hud, question, options, msg);
    let position = 0;
    let mistakes = 0;
    let locked = false;
    function show() {
      const [expr, answer, wrong] = level.questions[position];
      progress.textContent = `${position + 1} / ${level.questions.length}`;
      mistakesView.textContent = `${S.mistakes}: ${mistakes}`;
      question.innerHTML = "";
      const line = api.el("code", "", `print(${expr})`);
      question.append(line);
      bump(question, "slide-in");
      options.replaceChildren(...api.shuffle([answer, ...wrong]).map((value) => {
        const option = button(api, value, "button dict-option");
        option.dataset.value = value;
        return option;
      }));
    }
    options.addEventListener("click", async (event) => {
      const option = event.target.closest(".dict-option");
      if (!option || locked) return;
      const [expr, answer] = level.questions[position];
      if (option.dataset.value === answer) {
        locked = true;
        option.classList.add("picked");
        say(msg, `${S.correct} ${expr} → ${answer}`, "success");
        await api.sleep(900);
        locked = false;
        position += 1;
        if (position >= level.questions.length) { api.finish(byMistakes(mistakes), `${S.mistakes}: ${mistakes}`); return; }
        show();
      } else {
        mistakes += 1;
        mistakesView.textContent = `${S.mistakes}: ${mistakes}`;
        option.classList.add("wrong-pick");
        option.disabled = true;
        bump(option, "shake");
        say(msg, S.tryAgain, "error");
      }
    });
    show();
  };

  window.YD_EXTRA_GAMES = GAMES;
})();
