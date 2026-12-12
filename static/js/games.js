/* Yoş dasturçi — ōquv ōyinlari.
 * Har bir ōyin darajalardan iborat; natija (yulduzlar) brauzerda saqlanadi.
 */
(() => {
  "use strict";

  const shell = document.querySelector("[data-game]");
  if (!shell) return;

  const LANG = ["uz", "ru", "en"].includes(document.documentElement.lang) ? document.documentElement.lang : "en";
  const STARS_KEY = "yd-game-stars";
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------------------------------------------------------------- matnlar
  const T = {
    uz: {
      level: "Daraja", locked: "Avval oldingi darajani bajaring", next: "Keyingi daraja →", retry: "Qayta ōynaş",
      great: "Ajoyib!", good: "Yaxşi!", ok: "Bajarildi!", allDone: "Barça darajalar bajarildi! 🎉",
      levelDone: "{n}-daraja bajarildi", toHub: "Ōyinlar rōyxati", nextTopic: "Keyingi mavzu: {name} →", nextGame: "Keyingi ōyin: {name} →", continue: "Davom etiş ★",
      run: "Işga tuşiriş", reset: "Qaytadan", clear: "Tozalaş", undo: "Oxirgisini ōçiriş",
      // robot
      forward: "Oldinga", left: "Çapga buril", right: "Ōngga buril", repeat: "Takrorla", end: "Sikl oxiri",
      times: "marta", program: "Dastur", pyCode: "Python kodi", blocks: "Bloklar", maxBlocks: "kōpi bilan {n} ta blok",
      emptyProgram: "Dasturga buyruqlar qōşing.", hitWall: "Voy! Robot devorga urildi. 💥", notGoal: "Robot yulduzga yetib bormadi. Dasturni tekşiring.",
      tooMany: "Bloklar soni çegaradan oşdi! Sikldan (Takrorla) foydalaning.", robotWin: "Robot yulduzga yetdi! {n} ta blok işlatildi.",
      loopBody: "Takrorla tugmasidan keyin qōşilgan buyruqlar sikl içiga tuşadi. “Sikl oxiri” bilan yoping.",
      // types
      start: "Boşlaş", lives: "Jon", score: "Oçko", keys: "Klaviatura: 1, 2, 3, 4",
      typesRules: "Tepadan qiymatlar tuşadi. U yerga yetmasidan oldin tōḡri savatni bosing. 3 ta xato — ōyin tugaydi.",
      missed: "Qiymat tuşib ketdi!", gameOver: "Jonlar tugadi. Yana urinib kōring!", typesResult: "10 tadan {n} ta tōḡri.",
      hint_int: "Butun son: nuqtasiz va qōştirnoqsiz. // va len() ham int beradi.",
      hint_float: "Kasr son: nuqtasi bor. / bōliş har doim float beradi.",
      hint_str: "Matn: qōştirnoq içida. Raqam qōştirnoqda bōlsa ham str!",
      hint_bool: "Mantiqiy qiymat: True yoki False. Taqqoslaş natijasi ham bool.",
      // trace
      traceQ: "Bu kod ekranga nima çiqaradi?", steps: "▶ Qadam-baqadam kōriş", memory: "Xotira (ōzgaruvçilar)", output: "Ekran (natija)",
      correct: "Tōḡri! ✅", wrong: "Notōḡri. Kodni yana bir bor ōqib çiqing.", emptyMemory: "hali bōş",
      // bug
      findBug: "Xatoli qatorni toping va ustiga bosing.", notThis: "Bu qator tōḡri. Boşqasini qidiring.", fixedLine: "Tuzatilgan variant",
      bugFound: "Topdingiz! 🐞", errorType: "Xato turi",
      // turtle
      target: "Namuna (kulrang) va sizning çizmangiz", yourCode: "Sizning kodingiz", draw: "Çiziş",
      commands: "Buyruqlar: forward(n), backward(n), left(gradus), right(gradus), penup(), pendown(), color(\"red\"), circle(r), for i in range(n):",
      match: "Şakl namunaga tōliq mos keldi! {n} qator kod.", noMatch: "Şakl namunaga mos kelmadi. Kulrang çiziqlar bilan soliştiring.",
      errUnknown: "{line}-qator: “{cmd}” buyruḡi noma’lum.", errSyntax: "{line}-qator: buyruqni tuşunib bōlmadi.",
      errIndent: "{line}-qator: çekiniş (bōş joy) notōḡri. for içidagi qatorlar 4 bōş joy bilan suriladi.",
      errNumber: "{line}-qator: son yoki ifoda notōḡri.", errLong: "Juda kōp qadam — çeksiz sikl bōlişi mumkin.", errEmpty: "Avval kod yozing.",
      showSolution: "Yeçimni kōrsatiş",
    },
    ru: {
      level: "Уровень", locked: "Сначала пройдите предыдущий уровень", next: "Следующий уровень →", retry: "Сыграть ещё",
      great: "Отлично!", good: "Хорошо!", ok: "Пройдено!", allDone: "Все уровни пройдены! 🎉",
      levelDone: "Уровень {n} пройден", toHub: "Список игр", nextTopic: "Следующая тема: {name} →", nextGame: "Следующая игра: {name} →", continue: "Продолжить ★",
      run: "Запустить", reset: "Сначала", clear: "Очистить", undo: "Удалить последнее",
      forward: "Вперёд", left: "Налево", right: "Направо", repeat: "Повторить", end: "Конец цикла",
      times: "раз", program: "Программа", pyCode: "Код на Python", blocks: "Блоки", maxBlocks: "не более {n} блоков",
      emptyProgram: "Добавьте команды в программу.", hitWall: "Ой! Робот врезался в стену. 💥", notGoal: "Робот не дошёл до звезды. Проверьте программу.",
      tooMany: "Слишком много блоков! Используйте цикл (Повторить).", robotWin: "Робот дошёл до звезды! Использовано блоков: {n}.",
      loopBody: "Команды после «Повторить» попадают внутрь цикла. Закройте его кнопкой «Конец цикла».",
      start: "Начать", lives: "Жизни", score: "Очки", keys: "Клавиши: 1, 2, 3, 4",
      typesRules: "Сверху падают значения. Нажмите нужную корзину, пока значение не упало. 3 ошибки — конец игры.",
      missed: "Значение упало!", gameOver: "Жизни закончились. Попробуйте ещё раз!", typesResult: "Верно {n} из 10.",
      hint_int: "Целое число: без точки и кавычек. // и len() тоже дают int.",
      hint_float: "Дробное число: есть точка. Деление / всегда даёт float.",
      hint_str: "Строка: в кавычках. Даже цифры в кавычках — это str!",
      hint_bool: "Логическое значение: True или False. Результат сравнения — тоже bool.",
      traceQ: "Что выведет этот код?", steps: "▶ Смотреть по шагам", memory: "Память (переменные)", output: "Экран (вывод)",
      correct: "Верно! ✅", wrong: "Неверно. Прочитайте код ещё раз.", emptyMemory: "пока пусто",
      findBug: "Найдите строку с ошибкой и нажмите на неё.", notThis: "Эта строка правильная. Ищите дальше.", fixedLine: "Исправленный вариант",
      bugFound: "Нашли! 🐞", errorType: "Тип ошибки",
      target: "Образец (серый) и ваш рисунок", yourCode: "Ваш код", draw: "Нарисовать",
      commands: "Команды: forward(n), backward(n), left(градусы), right(градусы), penup(), pendown(), color(\"red\"), circle(r), for i in range(n):",
      match: "Фигура полностью совпала с образцом! Строк кода: {n}.", noMatch: "Фигура не совпала с образцом. Сравните с серыми линиями.",
      errUnknown: "Строка {line}: неизвестная команда «{cmd}».", errSyntax: "Строка {line}: не удалось разобрать команду.",
      errIndent: "Строка {line}: неверный отступ. Строки внутри for сдвигаются на 4 пробела.",
      errNumber: "Строка {line}: неверное число или выражение.", errLong: "Слишком много шагов — возможно, бесконечный цикл.", errEmpty: "Сначала напишите код.",
      showSolution: "Показать решение",
    },
    en: {
      level: "Level", locked: "Finish the previous level first", next: "Next level →", retry: "Play again",
      great: "Excellent!", good: "Good job!", ok: "Done!", allDone: "All levels complete! 🎉",
      levelDone: "Level {n} complete", toHub: "All games", nextTopic: "Next topic: {name} →", nextGame: "Next game: {name} →", continue: "Continue ★",
      run: "Run", reset: "Reset", clear: "Clear", undo: "Remove last",
      forward: "Forward", left: "Turn left", right: "Turn right", repeat: "Repeat", end: "End loop",
      times: "times", program: "Program", pyCode: "Python code", blocks: "Blocks", maxBlocks: "at most {n} blocks",
      emptyProgram: "Add some commands to the program.", hitWall: "Oops! The robot hit a wall. 💥", notGoal: "The robot did not reach the star. Check your program.",
      tooMany: "Too many blocks! Use a loop (Repeat).", robotWin: "The robot reached the star using {n} blocks!",
      loopBody: "Commands added after Repeat go inside the loop. Close it with End loop.",
      start: "Start", lives: "Lives", score: "Score", keys: "Keyboard: 1, 2, 3, 4",
      typesRules: "Values fall from the top. Click the right basket before they land. 3 mistakes and the game ends.",
      missed: "The value fell!", gameOver: "Out of lives. Try again!", typesResult: "{n} out of 10 correct.",
      hint_int: "Whole number: no dot, no quotes. // and len() also give an int.",
      hint_float: "Decimal number: it has a dot. Division / always gives a float.",
      hint_str: "Text: inside quotes. Even digits in quotes are a str!",
      hint_bool: "Boolean: True or False. A comparison result is a bool too.",
      traceQ: "What does this code print?", steps: "▶ Watch step by step", memory: "Memory (variables)", output: "Screen (output)",
      correct: "Correct! ✅", wrong: "Not quite. Read the code once more.", emptyMemory: "empty for now",
      findBug: "Find the line with the bug and click it.", notThis: "This line is fine. Keep looking.", fixedLine: "Fixed version",
      bugFound: "Found it! 🐞", errorType: "Error type",
      target: "Target (grey) and your drawing", yourCode: "Your code", draw: "Draw",
      commands: "Commands: forward(n), backward(n), left(degrees), right(degrees), penup(), pendown(), color(\"red\"), circle(r), for i in range(n):",
      match: "The shape matches the target! {n} lines of code.", noMatch: "The shape does not match. Compare it with the grey lines.",
      errUnknown: "Line {line}: unknown command “{cmd}”.", errSyntax: "Line {line}: could not understand this command.",
      errIndent: "Line {line}: wrong indentation. Lines inside for are indented by 4 spaces.",
      errNumber: "Line {line}: invalid number or expression.", errLong: "Too many steps — maybe an endless loop.", errEmpty: "Write some code first.",
      showSolution: "Show solution",
    },
  };
  const t = (key, vars) => fmt(T[LANG][key] ?? T.en[key] ?? key, vars);
  const L = (value) => (value && typeof value === "object" ? value[LANG] ?? value.en : value);
  function fmt(text, vars = {}) {
    return String(text).replace(/\{(\w+)\}/g, (_, name) => (name in vars ? vars[name] : `{${name}}`));
  }
  const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, reducedMotion ? Math.min(ms, 60) : ms));
  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function shuffle(items) {
    const copy = [...items];
    for (let i = copy.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [copy[i], copy[j]] = [copy[j], copy[i]];
    }
    return copy;
  }

  // ---------------------------------------------------------------- yulduzlar
  function loadAllStars() {
    try { return JSON.parse(localStorage.getItem(STARS_KEY) || "{}") || {}; } catch { return {}; }
  }
  function levelStars(slug) {
    const all = loadAllStars();
    return Array.isArray(all[slug]) ? all[slug] : [];
  }
  function saveStars(slug, level, stars) {
    const all = loadAllStars();
    const list = Array.isArray(all[slug]) ? all[slug] : [];
    list[level] = Math.max(list[level] || 0, stars);
    all[slug] = list;
    try { localStorage.setItem(STARS_KEY, JSON.stringify(all)); } catch { /* saqlab bōlmadi */ }
    document.dispatchEvent(new CustomEvent("yd:stars-changed"));
  }

  // ---------------------------------------------------------------- umumiy ramka
  const slug = shell.dataset.game;
  const levelCount = Number(shell.dataset.gameLevels) || 1;
  shell.textContent = "";
  const levelBar = el("nav", "level-bar");
  levelBar.setAttribute("aria-label", t("level"));
  const stage = el("div", "game-stage");
  const result = el("div", "game-result");
  result.hidden = true;
  shell.append(levelBar, stage, result);

  let current = 0;
  let cleanup = null;

  function isUnlocked(index, stars = levelStars(slug)) {
    return index === 0 || (stars[index - 1] || 0) > 0;
  }

  function renderLevelBar() {
    const stars = levelStars(slug);
    levelBar.textContent = "";
    for (let i = 0; i < levelCount; i += 1) {
      const button = el("button", "level-button");
      button.type = "button";
      const unlocked = isUnlocked(i, stars);
      button.disabled = !unlocked;
      if (i === current) {
        button.classList.add("active");
        button.setAttribute("aria-current", "step");
      }
      if (stars[i]) button.classList.add("done");
      button.title = unlocked ? `${t("level")} ${i + 1}` : t("locked");
      button.append(el("span", "level-number", unlocked ? String(i + 1) : "🔒"));
      button.append(el("span", "level-stars", "★".repeat(stars[i] || 0) + "☆".repeat(3 - (stars[i] || 0))));
      button.addEventListener("click", () => startLevel(i));
      levelBar.append(button);
    }
  }

  function startLevel(index) {
    if (cleanup) { cleanup(); cleanup = null; }
    current = index;
    result.hidden = true;
    result.textContent = "";
    stage.textContent = "";
    stage.classList.remove("stage-enter");
    void stage.offsetWidth;
    stage.classList.add("stage-enter");
    renderLevelBar();
    const header = el("div", "level-heading");
    header.append(el("span", "eyebrow", `${t("level")} ${index + 1} / ${levelCount}`));
    stage.append(header);
    GAMES[slug](index, header);
  }

  function finish(stars, message) {
    if (stars > 0) saveStars(slug, current, stars);
    renderLevelBar();
    result.textContent = "";
    const card = el("div", "result-card");
    const starRow = el("div", "result-stars");
    for (let i = 0; i < 3; i += 1) {
      const star = el("span", i < stars ? "result-star earned" : "result-star", "★");
      star.style.setProperty("--delay", `${200 + i * 260}ms`);
      starRow.append(star);
    }
    const isLast = current + 1 >= levelCount;
    const title = stars <= 0 ? t("gameOver") : isLast ? t("allDone") : stars === 3 ? t("great") : stars === 2 ? t("good") : t("ok");
    card.append(starRow, el("h2", "", title));
    if (stars > 0) card.append(el("p", "result-level", t("levelDone", { n: current + 1 })));
    if (message) card.append(el("p", "", message));
    const actions = el("div", "result-actions");
    const retry = el("button", "button button-secondary", t("retry"));
    retry.type = "button";
    retry.addEventListener("click", () => startLevel(current));
    actions.append(retry);
    if (stars > 0 && !isLast) {
      const next = el("button", "button button-primary", t("next"));
      next.type = "button";
      next.addEventListener("click", () => startLevel(current + 1));
      actions.append(next);
      setTimeout(() => next.focus(), 50);
    } else if (stars > 0) {
      // Ōyin tugadi — keyingi mavzu yoki keyingi ōyinga ōtiş (manzillar serverdan, til prefiksi bilan)
      const links = [
        [shell.dataset.nextTopicUrl, t("nextTopic", { name: shell.dataset.nextTopicTitle || "" })],
        [shell.dataset.nextGameUrl, t("nextGame", { name: shell.dataset.nextGameTitle || "" })],
        [shell.dataset.hubUrl || `/${LANG}/oyinlar/`, t("toHub")],
      ].filter(([href]) => href);
      links.forEach(([href, label], i) => {
        const link = el("a", i === 0 ? "button button-primary" : "button button-secondary", label);
        link.href = href;
        actions.append(link);
      });
      const first = actions.querySelector("a");
      if (first) setTimeout(() => first.focus(), 50);
    }
    card.append(actions);
    result.append(card);
    result.hidden = false;
    if (stars > 0 && window.ydConfetti) {
      const box = card.getBoundingClientRect();
      window.ydConfetti(box.left + box.width / 2, box.top + 40, stars * 30);
    }
  }

  // ================================================================ 1. ROBOT
  const ROBOT_LEVELS = [
    { map: ["R...*"], optimal: 4,
      hint: { uz: "“Oldinga” buyruḡini kerakli marta qōşing va işga tuşiring.", ru: "Добавьте команду «Вперёд» нужное число раз и запустите.", en: "Add Forward as many times as needed, then run." } },
    { map: ["R..", "##.", "##*"], optimal: 5,
      hint: { uz: "Robot ↓ pastga yurişi uçun avval ōngga burilişi kerak.", ru: "Чтобы идти вниз, роботу нужно сначала повернуть направо.", en: "To go down, the robot must turn right first." } },
    { map: ["R.##", "#..#", "##.*"], optimal: 9,
      hint: { uz: "Zinapoya: oldinga, buril, oldinga, buril... Algoritm — aniq ketma-ketlik!", ru: "Лесенка: вперёд, поворот, вперёд, поворот… Алгоритм — точная последовательность!", en: "Stairs: forward, turn, forward, turn… An algorithm is an exact sequence!" } },
    { map: ["R.......*"], optimal: 2, max: 3,
      hint: { uz: "Faqat 3 ta blok! “Takrorla 8 marta” içiga bitta “Oldinga” qōying.", ru: "Только 3 блока! Поместите один «Вперёд» внутрь «Повторить 8 раз».", en: "Only 3 blocks! Put one Forward inside Repeat 8 times." } },
    { map: ["R.###", "#..##", "##..#", "###.*"], optimal: 6, max: 7,
      hint: { uz: "Qaysi buyruqlar qaytarilayotganini toping va ularni sikl içiga joylang.", ru: "Найдите повторяющиеся команды и поместите их в цикл.", en: "Find the commands that repeat and put them inside a loop." } },
    { map: ["R...", "###.", "###.", "*..."], optimal: 4, max: 5,
      hint: { uz: "Sikl içida sikl! Har bir tomon: 3 marta oldinga, sōng buril.", ru: "Цикл внутри цикла! Каждая сторона: 3 раза вперёд, затем поворот.", en: "A loop inside a loop! Each side: forward 3 times, then turn." } },
    { map: ["R.####", "#..###", "##..##", "###..#", "####..", "#####*"], optimal: 5, max: 5,
      hint: { uz: "Uzun zinapoya, lekin atigi 5 ta blok mumkin.", ru: "Длинная лестница, но можно только 5 блоков.", en: "A long staircase, but only 5 blocks allowed." } },
    { map: ["R....", "####.", "..*#.", ".###.", "....."], optimal: 8, max: 10,
      hint: { uz: "Spiral! Tomonlar uzunligi ōzgaradi: 4, 4, 4, 2, 2.", ru: "Спираль! Длины сторон меняются: 4, 4, 4, 2, 2.", en: "A spiral! Side lengths change: 4, 4, 4, 2, 2." } },
  ];
  const DX = [1, 0, -1, 0];
  const DY = [0, 1, 0, -1];

  function robotGame(index, header) {
    const level = ROBOT_LEVELS[index];
    const rows = level.map.length;
    const cols = level.map[0].length;
    let start = { x: 0, y: 0 };
    let goal = { x: 0, y: 0 };
    level.map.forEach((row, y) => [...row].forEach((ch, x) => {
      if (ch === "R") start = { x, y };
      if (ch === "*") goal = { x, y };
    }));
    const isWall = (x, y) => x < 0 || y < 0 || x >= cols || y >= rows || level.map[y][x] === "#";

    let program = [];
    let runId = 0;

    header.append(el("p", "level-hint", L(level.hint)));
    if (level.max) header.append(el("p", "level-limit", `⚠ ${t("maxBlocks", { n: level.max })}`));

    const layout = el("div", "robot-layout");
    const boardWrap = el("div", "robot-board-wrap");
    const board = el("div", "robot-board");
    const cell = Math.max(34, Math.min(56, Math.floor((Math.min(stage.clientWidth || 600, 560) - 24) / cols)));
    board.style.setProperty("--cell", `${cell}px`);
    board.style.setProperty("--cols", cols);
    board.style.setProperty("--rows", rows);
    level.map.forEach((row) => [...row].forEach((ch) => {
      const square = el("div", ch === "#" ? "robot-cell wall" : "robot-cell");
      if (ch === "*") square.append(el("span", "robot-goal", "★"));
      board.append(square);
    }));
    const robot = el("div", "robot-sprite");
    robot.innerHTML = '<span class="robot-dir" aria-hidden="true"><span>➤</span></span><span class="robot-face" aria-hidden="true">🤖</span>';
    board.append(robot);
    boardWrap.append(board);
    const message = el("p", "game-message");
    message.setAttribute("role", "status");
    boardWrap.append(message);

    const side = el("div", "robot-side");
    const palette = el("div", "command-palette");
    const addButton = (label, icon, cls, onClick) => {
      const button = el("button", `command-button ${cls}`);
      button.type = "button";
      button.innerHTML = `<span aria-hidden="true">${icon}</span>`;
      button.append(document.createTextNode(label));
      button.addEventListener("click", onClick);
      palette.append(button);
      return button;
    };
    addButton(t("forward"), "⬆", "cmd-forward", () => addToken({ op: "forward" }));
    addButton(t("left"), "↺", "cmd-turn", () => addToken({ op: "left" }));
    addButton(t("right"), "↻", "cmd-turn", () => addToken({ op: "right" }));
    const repeatGroup = el("div", "repeat-group");
    const repeatButton = el("button", "command-button cmd-loop");
    repeatButton.type = "button";
    repeatButton.innerHTML = '<span aria-hidden="true">🔁</span>';
    repeatButton.append(document.createTextNode(t("repeat")));
    const repeatCount = el("select", "repeat-count");
    repeatCount.setAttribute("aria-label", t("times"));
    for (let n = 2; n <= 9; n += 1) repeatCount.append(new Option(`${n} ${t("times")}`, n));
    repeatButton.addEventListener("click", () => addToken({ op: "repeat", n: Number(repeatCount.value) }));
    repeatGroup.append(repeatButton, repeatCount);
    palette.append(repeatGroup);
    addButton(t("end"), "⤶", "cmd-end", () => addToken({ op: "end" }));

    const programHead = el("div", "program-head");
    const blockCounter = el("span", "block-counter");
    programHead.append(el("strong", "", t("program")), blockCounter);
    const programList = el("ol", "program-list");
    const loopNote = el("p", "loop-note", t("loopBody"));
    const codeHead = el("strong", "", t("pyCode"));
    const codeView = el("pre", "robot-code");

    const actions = el("div", "runner-actions");
    const runButton = el("button", "button button-primary", `${t("run")} ▶`);
    runButton.type = "button";
    const undoButton = el("button", "button button-secondary", `↶ ${t("undo")}`);
    undoButton.type = "button";
    const clearButton = el("button", "button button-secondary", t("clear"));
    clearButton.type = "button";
    actions.append(runButton, undoButton, clearButton);
    side.append(palette, programHead, programList, loopNote, actions, codeHead, codeView);
    layout.append(boardWrap, side);
    stage.append(layout);

    let rotation = 0;
    function place(x, y, rot) {
      robot.style.setProperty("--rx", x);
      robot.style.setProperty("--ry", y);
      robot.style.setProperty("--rot", `${rot * 90}deg`);
    }
    function resetRobot() {
      runId += 1;
      rotation = 0;
      robot.classList.remove("bump", "celebrate");
      place(start.x, start.y, 0);
      message.textContent = "";
      message.className = "game-message";
      programList.querySelectorAll(".running").forEach((node) => node.classList.remove("running"));
    }

    const blockCount = () => program.filter((token) => token.op !== "end").length;
    function depthAtEnd() {
      let depth = 0;
      program.forEach((token) => { if (token.op === "repeat") depth += 1; else if (token.op === "end" && depth > 0) depth -= 1; });
      return depth;
    }
    function addToken(token) {
      if (token.op === "end" && depthAtEnd() === 0) return;
      if (token.op !== "end" && level.max && blockCount() >= level.max) {
        showMessage(t("tooMany"), "error");
        board.classList.remove("shake"); void board.offsetWidth; board.classList.add("shake");
        return;
      }
      program.push(token);
      resetRobot();
      renderProgram(true);
    }
    function renderProgram(animateLast = false) {
      programList.textContent = "";
      const lines = [];
      let depth = 0;
      program.forEach((token, tokenIndex) => {
        if (token.op === "end") depth = Math.max(0, depth - 1);
        const item = el("li", `program-item op-${token.op}`);
        item.style.setProperty("--depth", depth);
        item.dataset.index = tokenIndex;
        const labels = {
          forward: `⬆ ${t("forward")}`,
          left: `↺ ${t("left")}`,
          right: `↻ ${t("right")}`,
          repeat: `🔁 ${t("repeat")} ${token.n} ${t("times")}:`,
          end: `⤶ ${t("end")}`,
        };
        item.append(el("span", "", labels[token.op]));
        const remove = el("button", "program-remove", "×");
        remove.type = "button";
        remove.setAttribute("aria-label", "×");
        remove.addEventListener("click", () => removeToken(tokenIndex));
        item.append(remove);
        if (animateLast && tokenIndex === program.length - 1) item.classList.add("pop-in");
        programList.append(item);
        const pad = "    ".repeat(depth);
        if (token.op === "forward") lines.push(`${pad}robot.forward()`);
        if (token.op === "left") lines.push(`${pad}robot.turn_left()`);
        if (token.op === "right") lines.push(`${pad}robot.turn_right()`);
        if (token.op === "repeat") lines.push(`${pad}for i in range(${token.n}):`);
        if (token.op === "repeat") depth += 1;
      });
      if (!program.length) programList.append(el("li", "program-empty", t("emptyProgram")));
      codeView.textContent = lines.join("\n") || "# ...";
      const used = blockCount();
      blockCounter.textContent = `${t("blocks")}: ${used}${level.max ? ` / ${level.max}` : ""}`;
      blockCounter.classList.toggle("over", Boolean(level.max && used > level.max));
      loopNote.hidden = depthAtEnd() === 0;
    }
    function removeToken(tokenIndex) {
      const token = program[tokenIndex];
      if (token.op === "repeat") {
        // sikl va uning yopuvçi "end" ini birga olib taşlaymiz, içidagilar qoladi
        let depth = 0;
        let endIndex = -1;
        for (let i = tokenIndex + 1; i < program.length; i += 1) {
          if (program[i].op === "repeat") depth += 1;
          if (program[i].op === "end") { if (depth === 0) { endIndex = i; break; } depth -= 1; }
        }
        program = program.filter((_, i) => i !== tokenIndex && i !== endIndex);
      } else {
        program.splice(tokenIndex, 1);
      }
      resetRobot();
      renderProgram();
    }

    function compile(tokens) {
      // [{op, index}] kōrinişidagi tekis qadamlar rōyxati
      let position = 0;
      function block() {
        const steps = [];
        while (position < tokens.length) {
          const token = tokens[position];
          const tokenIndex = position;
          position += 1;
          if (token.op === "end") return steps;
          if (token.op === "repeat") {
            const body = block();
            for (let k = 0; k < token.n; k += 1) {
              steps.push({ op: "loop", index: tokenIndex });
              steps.push(...body);
            }
          } else {
            steps.push({ op: token.op, index: tokenIndex });
          }
        }
        return steps;
      }
      return block();
    }

    function showMessage(text, kind) {
      message.textContent = text;
      message.className = `game-message ${kind || ""}`;
    }

    async function run() {
      if (!program.length) { showMessage(t("emptyProgram"), "error"); return; }
      resetRobot();
      const myRun = runId;
      const steps = compile(program).slice(0, 400);
      let x = start.x;
      let y = start.y;
      let dir = 0;
      runButton.disabled = true;
      const highlight = (tokenIndex) => {
        programList.querySelectorAll(".running").forEach((node) => node.classList.remove("running"));
        programList.querySelector(`[data-index="${tokenIndex}"]`)?.classList.add("running");
      };
      try {
        for (const step of steps) {
          if (myRun !== runId) return;
          highlight(step.index);
          if (step.op === "loop") { await sleep(120); continue; }
          if (step.op === "left" || step.op === "right") {
            dir = (dir + (step.op === "left" ? 3 : 1)) % 4;
            rotation += step.op === "left" ? -1 : 1;
            place(x, y, rotation);
            await sleep(320);
            continue;
          }
          const nx = x + DX[dir];
          const ny = y + DY[dir];
          if (isWall(nx, ny)) {
            robot.style.setProperty("--bx", `${DX[dir] * 10}px`);
            robot.style.setProperty("--by", `${DY[dir] * 10}px`);
            robot.classList.add("bump");
            showMessage(t("hitWall"), "error");
            return;
          }
          x = nx; y = ny;
          place(x, y, rotation);
          await sleep(360);
          if (x === goal.x && y === goal.y) break;
        }
        if (myRun !== runId) return;
        if (x === goal.x && y === goal.y) {
          robot.classList.add("celebrate");
          const used = blockCount();
          showMessage(t("robotWin", { n: used }), "success");
          const stars = used <= level.optimal ? 3 : used <= level.optimal + 2 ? 2 : 1;
          await sleep(700);
          if (myRun === runId) finish(stars, t("robotWin", { n: used }));
        } else {
          showMessage(t("notGoal"), "error");
        }
      } finally {
        runButton.disabled = false;
      }
    }

    runButton.addEventListener("click", run);
    undoButton.addEventListener("click", () => { if (program.length) removeToken(program.length - 1); });
    clearButton.addEventListener("click", () => { program = []; resetRobot(); renderProgram(); });
    resetRobot();
    renderProgram();
    cleanup = () => { runId += 1; };
  }

  // ================================================================ 2. TYPES
  const TYPE_LEVELS = [
    ["7", "3.5", '"hello"', "True", "-12", "0.25", "'A'", "False", "2026", "9.81"],
    ['"42"', "42.0", '"False"', "0", '"3.14"', "-0.5", "True", "''", "'7'", "100"],
    ["7 / 2", "7 // 2", '"5" + "5"', "3 > 2", 'len("abc")', "str(9)", 'int("8")', "10 / 5", "2 * 3.0", "5 == 5"],
  ];
  const TYPE_ANSWERS = {
    "7": "int", "3.5": "float", '"hello"': "str", "True": "bool", "-12": "int", "0.25": "float", "'A'": "str", "False": "bool", "2026": "int", "9.81": "float",
    '"42"': "str", "42.0": "float", '"False"': "str", "0": "int", '"3.14"': "str", "-0.5": "float", "''": "str", "'7'": "str", "100": "int",
    "7 / 2": "float", "7 // 2": "int", '"5" + "5"': "str", "3 > 2": "bool", 'len("abc")': "int", "str(9)": "str", 'int("8")': "int", "10 / 5": "float", "2 * 3.0": "float", "5 == 5": "bool",
  };
  const TYPE_NAMES = ["int", "float", "str", "bool"];
  const TYPE_DURATIONS = [7000, 5600, 7500];

  function typesGame(index, header) {
    header.append(el("p", "level-hint", t("typesRules")));
    const hud = el("div", "types-hud");
    const livesView = el("span", "hud-lives");
    const scoreView = el("span", "hud-score");
    const progressView = el("span", "hud-progress");
    hud.append(livesView, scoreView, progressView);
    const arena = el("div", "types-arena");
    const startButton = el("button", "button button-primary types-start", `${t("start")} ▶`);
    startButton.type = "button";
    arena.append(startButton);
    const baskets = el("div", "types-baskets");
    const basketButtons = TYPE_NAMES.map((name, i) => {
      const button = el("button", `type-basket basket-${name}`);
      button.type = "button";
      button.innerHTML = `<span class="basket-key">${i + 1}</span><span class="basket-icon" aria-hidden="true">🧺</span><code>${name}</code>`;
      button.addEventListener("click", () => answer(name, button));
      baskets.append(button);
      return button;
    });
    const feedback = el("p", "game-message types-feedback");
    feedback.setAttribute("role", "status");
    stage.append(hud, arena, baskets, feedback, el("p", "keys-hint", t("keys")));

    const queue = shuffle(TYPE_LEVELS[index]);
    let lives = 3;
    let correct = 0;
    let position = -1;
    let active = null;
    let frame = 0;
    let running = false;
    let timer = 0;

    function renderHud() {
      livesView.textContent = `${t("lives")}: ${"❤️".repeat(lives)}${"🤍".repeat(3 - lives)}`;
      scoreView.textContent = `${t("score")}: ${correct}`;
      progressView.textContent = `${Math.max(0, position + 1)} / ${queue.length}`;
    }
    renderHud();

    function nextItem() {
      position += 1;
      renderHud();
      if (position >= queue.length) { endGame(); return; }
      const value = queue[position];
      const node = el("div", "falling-value");
      node.innerHTML = `<code></code>`;
      node.querySelector("code").textContent = value;
      node.style.left = `${10 + Math.random() * 55}%`;
      arena.append(node);
      active = { value, node, startTime: performance.now(), done: false };
      const height = arena.clientHeight - 50;
      const duration = TYPE_DURATIONS[index];
      const tick = (now) => {
        if (!active || active.node !== node || active.done) return;
        const progress = (now - active.startTime) / duration;
        node.style.transform = `translateY(${Math.min(progress, 1) * height}px)`;
        if (progress >= 1) { missed(); return; }
        frame = requestAnimationFrame(tick);
      };
      frame = requestAnimationFrame(tick);
    }

    function explain(value) {
      const type = TYPE_ANSWERS[value];
      return `type(${value}) → ${type}. ${t(`hint_${type}`)}`;
    }

    function loseLife() {
      lives -= 1;
      renderHud();
      arena.classList.remove("shake"); void arena.offsetWidth; arena.classList.add("shake");
    }

    function missed() {
      const item = active;
      item.done = true;
      item.node.classList.add("splat");
      feedback.className = "game-message types-feedback error";
      feedback.textContent = `${t("missed")} ${explain(item.value)}`;
      loseLife();
      timer = setTimeout(() => { item.node.remove(); proceed(); }, 1500);
    }

    function answer(name, button) {
      if (!running || !active || active.done) return;
      const item = active;
      item.done = true;
      cancelAnimationFrame(frame);
      const right = TYPE_ANSWERS[item.value] === name;
      if (right) {
        correct += 1;
        const from = item.node.getBoundingClientRect();
        const to = button.getBoundingClientRect();
        const current = new DOMMatrix(getComputedStyle(item.node).transform);
        item.node.classList.add("caught");
        item.node.style.transform = `translate(${to.left + to.width / 2 - (from.left + from.width / 2)}px, ${current.m42 + (to.top - from.top)}px) scale(.3)`;
        button.classList.remove("bounce"); void button.offsetWidth; button.classList.add("bounce");
        feedback.className = "game-message types-feedback success";
        feedback.textContent = `✓ type(${item.value}) → ${name}`;
        renderHud();
        timer = setTimeout(() => { item.node.remove(); proceed(); }, 650);
      } else {
        item.node.classList.add("wrong");
        button.classList.remove("nope"); void button.offsetWidth; button.classList.add("nope");
        feedback.className = "game-message types-feedback error";
        feedback.textContent = `✗ ${explain(item.value)}`;
        loseLife();
        timer = setTimeout(() => { item.node.remove(); proceed(); }, 2200);
      }
    }

    function proceed() {
      active = null;
      if (lives <= 0) { endGame(); return; }
      nextItem();
    }

    function endGame() {
      running = false;
      active = null;
      basketButtons.forEach((button) => { button.disabled = true; });
      if (lives <= 0) { finish(0, t("typesResult", { n: correct })); return; }
      const mistakes = 3 - lives;
      finish(mistakes === 0 ? 3 : mistakes === 1 ? 2 : 1, t("typesResult", { n: correct }));
    }

    const onKey = (event) => {
      const number = Number(event.key);
      if (number >= 1 && number <= 4 && running && !event.target.closest("input, textarea, select")) {
        answer(TYPE_NAMES[number - 1], basketButtons[number - 1]);
      }
    };
    document.addEventListener("keydown", onKey);
    startButton.addEventListener("click", () => {
      startButton.remove();
      running = true;
      nextItem();
    });
    cleanup = () => {
      running = false;
      cancelAnimationFrame(frame);
      clearTimeout(timer);
      document.removeEventListener("keydown", onKey);
    };
  }

  // ================================================================ 3. TRACE
  // qadam: [qator, {ōzgarişlar (null = ōçiriş)}, ekranga çiqiş?]
  const TRACE_LEVELS = [
    { code: ["x = 5", "y = x + 3", "x = 10", "print(y)"], options: ["8", "13", "15", "5"], answer: 0,
      steps: [[0, { x: "5" }], [1, { y: "8" }], [2, { x: "10" }], [3, {}, "8"]],
      explain: { uz: "y = x + 3 bajarilganda x hali 5 edi, şuning uçun y = 8. Keyin x ōzgarsa ham y ōzgarmaydi.", ru: "Когда выполнялось y = x + 3, x был равен 5, поэтому y = 8. Последующее изменение x не меняет y.", en: "When y = x + 3 ran, x was still 5, so y = 8. Changing x later does not change y." } },
    { code: ["a = 7", "b = 2", "print(a // b, a % b)"], options: ["3 1", "3.5 1", "3 0", "2 1"], answer: 0,
      steps: [[0, { a: "7" }], [1, { b: "2" }], [2, {}, "3 1"]],
      explain: { uz: "// — butun bōliş (7 // 2 = 3), % — qoldiq (7 % 2 = 1).", ru: "// — целочисленное деление (7 // 2 = 3), % — остаток (7 % 2 = 1).", en: "// is floor division (7 // 2 = 3), % is the remainder (7 % 2 = 1)." } },
    { code: ['name = "Ali"', 'greeting = "Hi " + name', "print(greeting * 2)"], options: ["Hi AliHi Ali", "Hi Ali 2", "Hi Ali Hi Ali", "Error"], answer: 0,
      steps: [[0, { name: "'Ali'" }], [1, { greeting: "'Hi Ali'" }], [2, {}, "Hi AliHi Ali"]],
      explain: { uz: "+ matnlarni ulaydi, * esa matnni takrorlaydi. Orada bōş joy qōşilmaydi.", ru: "+ склеивает строки, * повторяет строку. Пробел между повторами не добавляется.", en: "+ joins strings and * repeats a string. No space is added between copies." } },
    { code: ["score = 75", "if score >= 86:", '    print("A")', "elif score >= 71:", '    print("B")', "else:", '    print("C")'], options: ["A", "B", "C", "B\nC"], answer: 1,
      steps: [[0, { score: "75" }], [1, {}], [3, {}], [4, {}, "B"]],
      explain: { uz: "75 >= 86 — False, keyin 75 >= 71 — True. Birinçi True şart bajariladi, qolganlari tekşirilmaydi.", ru: "75 >= 86 — False, затем 75 >= 71 — True. Выполняется первая истинная ветка, остальные пропускаются.", en: "75 >= 86 is False, then 75 >= 71 is True. Only the first true branch runs; the rest are skipped." } },
    { code: ["x = 4", "y = 9", "print(x > 3 and y < 5)"], options: ["True", "False", "4", "Error"], answer: 1,
      steps: [[0, { x: "4" }], [1, { y: "9" }], [2, {}, "False"]],
      explain: { uz: "x > 3 — True, y < 5 — False. and faqat ikkalasi ham True bōlsa True beradi.", ru: "x > 3 — True, y < 5 — False. and даёт True, только если обе части True.", en: "x > 3 is True, y < 5 is False. and is True only when both sides are True." } },
    { code: ["total = 0", "for i in range(1, 4):", "    total = total + i", "print(total)"], options: ["6", "10", "3", "4"], answer: 0,
      steps: [[0, { total: "0" }], [1, { i: "1" }], [2, { total: "1" }], [1, { i: "2" }], [2, { total: "3" }], [1, { i: "3" }], [2, { total: "6" }], [3, {}, "6"]],
      explain: { uz: "range(1, 4) — 1, 2, 3 (4 kirmaydi). 0 + 1 + 2 + 3 = 6.", ru: "range(1, 4) — это 1, 2, 3 (4 не входит). 0 + 1 + 2 + 3 = 6.", en: "range(1, 4) gives 1, 2, 3 (4 is excluded). 0 + 1 + 2 + 3 = 6." } },
    { code: ["n = 1", "while n < 20:", "    n = n * 2", "print(n)"], options: ["16", "32", "20", "64"], answer: 1,
      steps: [[0, { n: "1" }], [1, {}], [2, { n: "2" }], [1, {}], [2, { n: "4" }], [1, {}], [2, { n: "8" }], [1, {}], [2, { n: "16" }], [1, {}], [2, { n: "32" }], [1, {}], [3, {}, "32"]],
      explain: { uz: "n = 16 bōlganda 16 < 20 hali True, şuning uçun yana ikkiga kōpaytiriladi: 32. Şundan keyin sikl tōxtaydi.", ru: "При n = 16 условие 16 < 20 ещё True, поэтому n удваивается до 32. После этого цикл останавливается.", en: "When n is 16, 16 < 20 is still True, so n doubles to 32. Then the loop stops." } },
    { code: ["for i in range(3):", "    print(i * 2)"], options: ["0\n2\n4", "2\n4\n6", "0\n2\n4\n6", "0\n1\n2"], answer: 0,
      steps: [[0, { i: "0" }], [1, {}, "0"], [0, { i: "1" }], [1, {}, "2"], [0, { i: "2" }], [1, {}, "4"]],
      explain: { uz: "range(3) — 0, 1, 2. Har birini 2 ga kōpaytiramiz: 0, 2, 4.", ru: "range(3) — это 0, 1, 2. Умножаем каждое на 2: 0, 2, 4.", en: "range(3) gives 0, 1, 2. Each is doubled: 0, 2, 4." } },
    { code: ['fruits = ["apple", "pear", "grape"]', 'fruits.append("plum")', "print(fruits[1], len(fruits))"], options: ["apple 4", "pear 4", "pear 3", "apple 3"], answer: 1,
      steps: [[0, { fruits: "['apple', 'pear', 'grape']" }], [1, { fruits: "['apple', 'pear', 'grape', 'plum']" }], [2, {}, "pear 4"]],
      explain: { uz: "Indekslar 0 dan boşlanadi: fruits[1] — ikkinçi element. append() bitta element qōşdi, endi 4 ta.", ru: "Индексы начинаются с 0: fruits[1] — второй элемент. append() добавил элемент, теперь их 4.", en: "Indexes start at 0: fruits[1] is the second item. append() added one, so there are 4." } },
    { code: ["nums = [3, 8, 1, 6]", "nums.sort()", "print(nums[-1] - nums[0])"], options: ["7", "3", "5", "-5"], answer: 0,
      steps: [[0, { nums: "[3, 8, 1, 6]" }], [1, { nums: "[1, 3, 6, 8]" }], [2, {}, "7"]],
      explain: { uz: "sort() rōyxatni ōsiş tartibida joylaydi: [1, 3, 6, 8]. nums[-1] — oxirgi element (8). 8 − 1 = 7.", ru: "sort() упорядочивает список: [1, 3, 6, 8]. nums[-1] — последний элемент (8). 8 − 1 = 7.", en: "sort() orders the list: [1, 3, 6, 8]. nums[-1] is the last item (8). 8 − 1 = 7." } },
    { code: ["def square(n):", "    return n * n", "", "result = square(4) + 1", "print(result)"], options: ["17", "16", "25", "9"], answer: 0,
      steps: [[0, {}], [3, {}], [1, { n: "4" }], [3, { n: null, result: "17" }], [4, {}, "17"]],
      explain: { uz: "square(4) funksiyasi 4 * 4 = 16 ni qaytaradi, unga 1 qōşiladi. n faqat funksiya içida yaşaydi.", ru: "square(4) возвращает 4 * 4 = 16, к нему прибавляется 1. Переменная n живёт только внутри функции.", en: "square(4) returns 4 * 4 = 16, then 1 is added. n only exists inside the function." } },
    { code: ["def greet(name, times=2):", "    for i in range(times):", '        print("Hi " + name)', "", 'greet("Ali", 1)', 'greet("Vali")'], options: ["Hi Ali\nHi Vali\nHi Vali", "Hi Ali\nHi Ali\nHi Vali", "Hi Ali\nHi Vali", "Hi Vali\nHi Vali"], answer: 0,
      steps: [[0, {}], [4, {}], [1, { name: "'Ali'", times: "1", i: "0" }], [2, {}, "Hi Ali"], [5, { name: null, times: null, i: null }], [1, { name: "'Vali'", times: "2", i: "0" }], [2, {}, "Hi Vali"], [1, { i: "1" }], [2, {}, "Hi Vali"]],
      explain: { uz: "Birinçi çaqiruvda times = 1. Ikkinçisida times berilmagan, şuning uçun standart qiymat 2 işlatiladi.", ru: "В первом вызове times = 1. Во втором times не передан, поэтому берётся значение по умолчанию 2.", en: "The first call uses times = 1. The second call omits times, so the default 2 is used." } },
  ];

  function codeBlock(lines, className = "trace-code") {
    const pre = el("pre", className);
    lines.forEach((line, i) => {
      const row = el("span", "code-line");
      row.dataset.line = i;
      row.append(el("span", "line-number", String(i + 1)), el("span", "line-text", line || " "));
      pre.append(row);
    });
    return pre;
  }

  function traceGame(index, header) {
    const level = TRACE_LEVELS[index];
    header.append(el("p", "level-hint", t("traceQ")));
    const layout = el("div", "trace-layout");
    const code = codeBlock(level.code);
    const optionsBox = el("div", "trace-options");
    const message = el("p", "game-message");
    message.setAttribute("role", "status");
    let attempts = 0;
    let solved = false;
    const optionButtons = level.options.map((option, i) => {
      const button = el("button", "trace-option");
      button.type = "button";
      button.append(el("pre", "", option));
      button.addEventListener("click", () => {
        if (solved) return;
        attempts += 1;
        if (i === level.answer) {
          solved = true;
          button.classList.add("correct");
          optionButtons.forEach((other) => { other.disabled = true; });
          message.className = "game-message success";
          message.textContent = t("correct");
          reveal();
        } else {
          button.classList.add("wrong");
          button.disabled = true;
          message.className = "game-message error";
          message.textContent = t("wrong");
        }
      });
      optionsBox.append(button);
      return button;
    });
    layout.append(code, optionsBox);
    stage.append(layout, message);

    let playId = 0;
    function reveal() {
      const panel = el("div", "trace-explain");
      panel.append(el("p", "explain-text", L(level.explain)));
      const memoryWrap = el("div", "memory-panel");
      memoryWrap.append(el("strong", "", t("memory")));
      const memory = el("div", "memory-boxes");
      memoryWrap.append(memory);
      const outputWrap = el("div", "output-panel");
      outputWrap.append(el("strong", "", t("output")));
      const output = el("pre", "trace-output");
      outputWrap.append(output);
      const viz = el("div", "trace-viz");
      viz.append(memoryWrap, outputWrap);
      const actions = el("div", "runner-actions");
      const play = el("button", "button button-secondary", t("steps"));
      play.type = "button";
      const next = el("button", "button button-primary", t("continue"));
      next.type = "button";
      actions.append(play, next);
      panel.append(viz, actions);
      stage.append(panel);

      async function animate() {
        playId += 1;
        const myPlay = playId;
        memory.textContent = "";
        memory.append(el("span", "memory-empty", t("emptyMemory")));
        output.textContent = "";
        const boxes = new Map();
        for (const [line, changes, printed] of level.steps) {
          if (myPlay !== playId) return;
          code.querySelectorAll(".code-line").forEach((row) => row.classList.toggle("active", Number(row.dataset.line) === line));
          Object.entries(changes).forEach(([name, value]) => {
            memory.querySelector(".memory-empty")?.remove();
            if (value === null) {
              const box = boxes.get(name);
              if (box) { box.classList.add("leaving"); setTimeout(() => box.remove(), 400); boxes.delete(name); }
              return;
            }
            let box = boxes.get(name);
            if (!box) {
              box = el("div", "memory-box pop-in");
              box.append(el("span", "memory-name", name), el("code", "memory-value"));
              memory.append(box);
              boxes.set(name, box);
            }
            box.querySelector(".memory-value").textContent = value;
            box.classList.remove("changed"); void box.offsetWidth; box.classList.add("changed");
          });
          if (printed !== undefined) {
            const lineNode = el("span", "out-line", printed);
            output.append(lineNode, document.createTextNode("\n"));
          }
          await sleep(950);
        }
        if (myPlay === playId) code.querySelectorAll(".code-line.active").forEach((row) => row.classList.remove("active"));
      }
      play.addEventListener("click", animate);
      next.addEventListener("click", () => finish(attempts === 1 ? 3 : attempts === 2 ? 2 : 1, L(level.explain)));
      animate();
      panel.scrollIntoView({ behavior: reducedMotion ? "auto" : "smooth", block: "nearest" });
    }
    cleanup = () => { playId += 1; };
  }

  // ================================================================ 4. BUG
  const BUG_LEVELS = [
    { code: ['name = "Aziza"', 'print("Hello, " + name)', 'print("Welcome!)'], bug: 2, fix: 'print("Welcome!")', type: "SyntaxError",
      explain: { uz: "Matn qōştirnoq bilan boşlansa, xuddi şunday qōştirnoq bilan yopilişi şart.", ru: "Если строка открыта кавычкой, её нужно закрыть такой же кавычкой.", en: "A string that opens with a quote must close with the same quote." } },
    { code: ["age = 12", "if age >= 10", '    print("Big")', "else:", '    print("Small")'], bug: 1, fix: "if age >= 10:", type: "SyntaxError",
      explain: { uz: "if, elif, else, for, while va def qatorlari ikki nuqta (:) bilan tugaydi.", ru: "Строки if, elif, else, for, while и def заканчиваются двоеточием (:).", en: "Lines starting with if, elif, else, for, while, and def end with a colon (:)." } },
    { code: ["for i in range(3):", "print(i)", 'print("Done")'], bug: 1, fix: "    print(i)", type: "IndentationError",
      explain: { uz: "Sikl içidagi buyruqlar 4 bōş joy bilan içkariga suriladi. Python bloklarni çekiniş orqali taniydi.", ru: "Команды внутри цикла сдвигаются на 4 пробела. Python определяет блоки по отступам.", en: "Commands inside a loop are indented by 4 spaces. Python recognises blocks by indentation." } },
    { code: ["x = 5", "if x = 5:", '    print("Five")'], bug: 1, fix: "if x == 5:", type: "SyntaxError",
      explain: { uz: "= — qiymat beriş, == — tenglikni tekşiriş. Şartda == işlatiladi.", ru: "= — присваивание, == — проверка равенства. В условии нужен ==.", en: "= assigns a value, == checks equality. Conditions need ==." } },
    { code: ["age = 12", 'text = "I am " + age + " years old"', "print(text)"], bug: 1, fix: 'text = "I am " + str(age) + " years old"', type: "TypeError",
      explain: { uz: "Matnga sonni tōḡridan-tōḡri qōşib bōlmaydi. Avval str() bilan matnga aylantiring.", ru: "Нельзя напрямую сложить строку и число. Сначала превратите число в строку через str().", en: "You cannot add a number to a string directly. Convert it with str() first." } },
    { code: ['colors = ["red", "green", "blue"]', "print(colors[0])", "print(colors[3])"], bug: 2, fix: "print(colors[2])", type: "IndexError",
      explain: { uz: "3 ta elementli rōyxatda indekslar 0, 1, 2. colors[3] mavjud emas.", ru: "В списке из 3 элементов индексы 0, 1, 2. Элемента colors[3] нет.", en: "A 3-item list has indexes 0, 1, 2. colors[3] does not exist." } },
    { code: ["def add(a, b):", "    a + b", "", "total = add(2, 3)", "print(total)"], bug: 1, fix: "    return a + b", type: { uz: "Mantiqiy xato (None)", ru: "Логическая ошибка (None)", en: "Logic error (None)" },
      explain: { uz: "return yozilmasa, funksiya None qaytaradi va ekranga None çiqadi.", ru: "Без return функция возвращает None, и на экран выводится None.", en: "Without return the function gives back None, so None is printed." } },
    { code: ["n = 0", "while n < 5:", "    print(n)", "    n = n - 1"], bug: 3, fix: "    n = n + 1", type: { uz: "Çeksiz sikl", ru: "Бесконечный цикл", en: "Endless loop" },
      explain: { uz: "n kamayib boryapti, şuning uçun n < 5 şarti heç qaçon False bōlmaydi. n ni oşiriş kerak.", ru: "n уменьшается, поэтому условие n < 5 никогда не станет False. n нужно увеличивать.", en: "n keeps decreasing, so n < 5 never becomes False. n must increase." } },
  ];

  function bugGame(index, header) {
    const level = BUG_LEVELS[index];
    header.append(el("p", "level-hint", t("findBug")));
    const pre = el("div", "bug-code");
    const message = el("p", "game-message");
    message.setAttribute("role", "status");
    let attempts = 0;
    let found = false;
    level.code.forEach((line, i) => {
      if (!line) { pre.append(el("div", "bug-spacer")); return; }
      const button = el("button", "bug-line");
      button.type = "button";
      button.append(el("span", "line-number", String(i + 1)), el("code", "line-text", line));
      button.addEventListener("click", () => {
        if (found) return;
        attempts += 1;
        if (i === level.bug) {
          found = true;
          button.classList.add("found");
          pre.querySelectorAll(".bug-line").forEach((other) => { other.disabled = true; });
          message.className = "game-message success";
          message.textContent = t("bugFound");
          showFix(button);
        } else {
          button.classList.remove("miss"); void button.offsetWidth; button.classList.add("miss");
          message.className = "game-message error";
          message.textContent = t("notThis");
        }
      });
      pre.append(button);
    });
    stage.append(pre, message);

    function showFix(button) {
      const panel = el("div", "bug-explain");
      const badge = el("span", "error-badge", `${t("errorType")}: ${L(level.type)}`);
      panel.append(badge, el("p", "explain-text", L(level.explain)));
      const diff = el("div", "bug-diff");
      diff.append(el("code", "diff-old", `− ${level.code[level.bug]}`), el("code", "diff-new", `+ ${level.fix}`));
      panel.append(el("strong", "", t("fixedLine")), diff);
      const next = el("button", "button button-primary", t("continue"));
      next.type = "button";
      next.addEventListener("click", () => finish(attempts === 1 ? 3 : attempts === 2 ? 2 : 1, L(level.explain)));
      panel.append(next);
      stage.append(panel);
      setTimeout(() => {
        button.querySelector(".line-text").textContent = level.fix;
        button.classList.add("fixed");
      }, reducedMotion ? 0 : 900);
    }
  }

  // ================================================================ 5. TURTLE
  const TURTLE_LEVELS = [
    { start: [-50, -50], solution: "for i in range(4):\n    forward(100)\n    left(90)", starter: "forward(100)\nleft(90)\n",
      hint: { uz: "Kvadrat: 4 ta teng tomon va 90° buriliş. Bir xil qatorlarni for bilan takrorlang.", ru: "Квадрат: 4 равные стороны и поворот на 90°. Повторите одинаковые строки с помощью for.", en: "A square: 4 equal sides and 90° turns. Repeat the same lines with for." } },
    { start: [-60, -45], solution: "for i in range(3):\n    forward(120)\n    left(120)", starter: "",
      hint: { uz: "Teng tomonli uçburçak: taşqi burçak 360 / 3 = 120°.", ru: "Равносторонний треугольник: внешний угол 360 / 3 = 120°.", en: "Equilateral triangle: the outer angle is 360 / 3 = 120°." } },
    { start: [-35, -60], solution: "for i in range(6):\n    forward(70)\n    left(60)", starter: "",
      hint: { uz: "Oltiburçak: tomon uzunligi 70, buriliş 360 / 6.", ru: "Шестиугольник: сторона 70, поворот 360 / 6.", en: "Hexagon: side length 70, turn 360 / 6." } },
    { start: [-75, 25], solution: "for i in range(5):\n    forward(150)\n    right(144)", starter: "",
      hint: { uz: "Yulduz: 5 marta 150 qadam yuring va ōngga 144° buriling.", ru: "Звезда: 5 раз пройдите 150 шагов и поверните направо на 144°.", en: "Star: 5 times go forward 150 and turn right 144°." } },
    { start: [0, 0], solution: "for i in range(1, 9):\n    forward(i * 20)\n    left(90)", starter: "for i in range(1, 9):\n    ",
      hint: { uz: "Spiral: har safar çiziq uzunroq. i ōzgaruvçisidan foydalaning: forward(i * 20).", ru: "Спираль: каждая линия длиннее. Используйте переменную i: forward(i * 20).", en: "Spiral: each line is longer. Use the variable i: forward(i * 20)." } },
    { start: [0, 0], solution: "for i in range(6):\n    for j in range(4):\n        forward(60)\n        left(90)\n    left(60)", starter: "",
      hint: { uz: "Gul: 6 ta kvadrat, har biridan keyin 60° buriling. Sikl içida sikl kerak!", ru: "Цветок: 6 квадратов, после каждого поворот на 60°. Нужен цикл внутри цикла!", en: "Flower: 6 squares, turning 60° after each one. You need a loop inside a loop!" } },
  ];

  class TurtleError extends Error {
    constructor(key, vars) { super(t(key, vars)); }
  }

  const IGNORED_TURTLE = new Set(["speed", "shape", "hideturtle", "ht", "showturtle", "st", "done", "mainloop", "exitonclick", "bgcolor", "pensize", "width", "title", "Screen", "Turtle"]);

  function parseTurtle(source) {
    const lines = [];
    source.replace(/\t/g, "    ").split("\n").forEach((raw, i) => {
      const withoutComment = raw.replace(/#.*$/, "");
      if (!withoutComment.trim()) return;
      const text = withoutComment.trim();
      if (/^(import\s+turtle|from\s+turtle\s+import\s+\*)/.test(text)) return;
      if (/^\w+\s*=\s*turtle\.(Turtle|Screen)\(\)$/.test(text)) return;
      lines.push({ indent: withoutComment.match(/^ */)[0].length, text, lineNo: i + 1 });
    });
    let position = 0;
    function block(indent) {
      const nodes = [];
      while (position < lines.length) {
        const line = lines[position];
        if (line.indent < indent) break;
        if (line.indent > indent) throw new TurtleError("errIndent", { line: line.lineNo });
        position += 1;
        const loop = line.text.match(/^for\s+([A-Za-z_]\w*)\s+in\s+range\s*\((.*)\)\s*:$/);
        if (loop) {
          const next = lines[position];
          if (!next || next.indent <= indent) throw new TurtleError("errIndent", { line: line.lineNo + 1 });
          nodes.push({ kind: "for", name: loop[1], args: loop[2], lineNo: line.lineNo, body: block(next.indent) });
          continue;
        }
        const call = line.text.match(/^(?:[A-Za-z_]\w*\.)?([A-Za-z_]\w*)\s*\((.*)\)$/);
        if (!call) throw new TurtleError("errSyntax", { line: line.lineNo });
        nodes.push({ kind: "call", name: call[1], args: call[2], lineNo: line.lineNo });
      }
      return nodes;
    }
    const program = block(lines.length ? lines[0].indent : 0);
    if (position < lines.length) throw new TurtleError("errIndent", { line: lines[position].lineNo });
    return program;
  }

  function evalNumber(expression, scope, lineNo) {
    const text = expression.trim();
    if (!text || !/^[\w\s+\-*/().%]*$/.test(text)) throw new TurtleError("errNumber", { line: lineNo });
    let unknown = false;
    const replaced = text.replace(/[A-Za-z_]\w*/g, (name) => {
      if (name in scope) return `(${scope[name]})`;
      unknown = true;
      return "0";
    });
    if (unknown) throw new TurtleError("errNumber", { line: lineNo });
    let value;
    try { value = Function(`"use strict"; return (${replaced});`)(); } catch { throw new TurtleError("errNumber", { line: lineNo }); }
    if (typeof value !== "number" || !Number.isFinite(value)) throw new TurtleError("errNumber", { line: lineNo });
    return value;
  }

  function runTurtle(source, start) {
    const program = parseTurtle(source);
    const state = { x: start[0], y: start[1], heading: 0, pen: true, color: "#7258e8" };
    const actions = [];
    let ops = 0;
    const move = (distance) => {
      const rad = (state.heading * Math.PI) / 180;
      const to = { x: state.x + Math.cos(rad) * distance, y: state.y + Math.sin(rad) * distance };
      actions.push({ type: "move", from: { x: state.x, y: state.y }, to, pen: state.pen, color: state.color });
      state.x = to.x; state.y = to.y;
    };
    const turn = (angle) => {
      actions.push({ type: "turn", from: state.heading, to: state.heading + angle });
      state.heading += angle;
    };
    function exec(nodes, scope) {
      for (const node of nodes) {
        ops += 1;
        if (ops > 3000) throw new TurtleError("errLong");
        if (node.kind === "for") {
          const parts = node.args.split(",").map((part) => Math.trunc(evalNumber(part, scope, node.lineNo)));
          if (parts.length < 1 || parts.length > 3) throw new TurtleError("errNumber", { line: node.lineNo });
          const [from, to, step] = parts.length === 1 ? [0, parts[0], 1] : [parts[0], parts[1], parts[2] ?? 1];
          if (step === 0) throw new TurtleError("errNumber", { line: node.lineNo });
          for (let v = from; step > 0 ? v < to : v > to; v += step) {
            exec(node.body, { ...scope, [node.name]: v });
            if (ops > 3000) throw new TurtleError("errLong");
          }
          continue;
        }
        const name = node.name;
        const numberArg = () => evalNumber(node.args, scope, node.lineNo);
        if (["forward", "fd"].includes(name)) move(numberArg());
        else if (["backward", "back", "bk"].includes(name)) move(-numberArg());
        else if (["left", "lt"].includes(name)) turn(numberArg());
        else if (["right", "rt"].includes(name)) turn(-numberArg());
        else if (["penup", "pu", "up"].includes(name)) state.pen = false;
        else if (["pendown", "pd", "down"].includes(name)) state.pen = true;
        else if (["color", "pencolor"].includes(name)) {
          const colorMatch = node.args.match(/^\s*["']([#\w]+)["']\s*$/);
          if (!colorMatch) throw new TurtleError("errSyntax", { line: node.lineNo });
          state.color = colorMatch[1];
        } else if (name === "circle") {
          const radius = numberArg();
          const segments = 36;
          const side = (2 * Math.PI * Math.abs(radius)) / segments;
          for (let k = 0; k < segments; k += 1) {
            turn(radius >= 0 ? 5 : -5);
            move(side);
            turn(radius >= 0 ? 5 : -5);
          }
        } else if (IGNORED_TURTLE.has(name)) {
          // bezak buyruqlari — e’tiborsiz qoldiriladi
        } else {
          throw new TurtleError("errUnknown", { line: node.lineNo, cmd: name });
        }
      }
    }
    exec(program, {});
    return actions;
  }

  function samplePoints(actions) {
    const points = new Set();
    actions.forEach((action) => {
      if (action.type !== "move" || !action.pen) return;
      const length = Math.hypot(action.to.x - action.from.x, action.to.y - action.from.y);
      const steps = Math.max(1, Math.ceil(length / 3));
      for (let k = 0; k <= steps; k += 1) {
        const x = action.from.x + ((action.to.x - action.from.x) * k) / steps;
        const y = action.from.y + ((action.to.y - action.from.y) * k) / steps;
        points.add(`${Math.round(x / 4)},${Math.round(y / 4)}`);
      }
    });
    return points;
  }
  function coverage(a, b) {
    // a dagi nuqtalarning qança qismi b da (yoki qōşni katakda) bor
    if (!a.size) return 0;
    let hit = 0;
    a.forEach((key) => {
      const [x, y] = key.split(",").map(Number);
      for (let dx = -1; dx <= 1; dx += 1) {
        for (let dy = -1; dy <= 1; dy += 1) {
          if (b.has(`${x + dx},${y + dy}`)) { hit += 1; return; }
        }
      }
    });
    return hit / a.size;
  }
  const codeLines = (source) => source.split("\n").filter((line) => {
    const text = line.replace(/#.*$/, "").trim();
    return text && !/^(import\s+turtle|from\s+turtle|\w+\s*=\s*turtle\.)/.test(text);
  }).length;

  function turtleGame(index, header) {
    const level = TURTLE_LEVELS[index];
    header.append(el("p", "level-hint", L(level.hint)));
    const targetActions = runTurtle(level.solution, level.start);
    const targetPoints = samplePoints(targetActions);

    const layout = el("div", "turtle-layout");
    const canvasWrap = el("div", "turtle-canvas-wrap");
    canvasWrap.append(el("strong", "", t("target")));
    const canvas = el("canvas", "turtle-canvas");
    canvas.setAttribute("role", "img");
    canvas.setAttribute("aria-label", t("target"));
    canvasWrap.append(canvas);
    const editorWrap = el("div", "turtle-editor-wrap");
    const label = el("label", "", t("yourCode"));
    label.htmlFor = `turtle-code-${index}`;
    const editor = el("textarea", "playground-editor turtle-editor");
    editor.id = `turtle-code-${index}`;
    editor.spellcheck = false;
    editor.setAttribute("autocapitalize", "off");
    editor.value = level.starter;
    const help = el("p", "runner-hint", t("commands"));
    const actions = el("div", "runner-actions");
    const drawButton = el("button", "button button-primary", `${t("draw")} ▶`);
    drawButton.type = "button";
    const clearButton = el("button", "button button-secondary", t("reset"));
    clearButton.type = "button";
    const solutionButton = el("button", "button button-secondary solution-button", t("showSolution"));
    solutionButton.type = "button";
    solutionButton.hidden = true;
    actions.append(drawButton, clearButton, solutionButton);
    const message = el("p", "game-message");
    message.setAttribute("role", "status");
    editorWrap.append(label, editor, help, actions, message);
    layout.append(canvasWrap, editorWrap);
    stage.append(layout);

    const SIZE = 400;
    const ratio = window.devicePixelRatio || 1;
    canvas.width = SIZE * ratio;
    canvas.height = SIZE * ratio;
    const ctx = canvas.getContext("2d");
    ctx.scale(ratio, ratio);
    const toScreen = (p) => ({ x: SIZE / 2 + p.x, y: SIZE / 2 - p.y });
    const styles = getComputedStyle(document.documentElement);
    const lineColor = styles.getPropertyValue("--border").trim() || "#e9ebf2";
    const accent = styles.getPropertyValue("--accent").trim() || "#7258e8";

    let drawn = [];
    let turtle = { x: level.start[0], y: level.start[1], heading: 0 };
    let animId = 0;
    let failures = 0;

    function paint(partial) {
      ctx.clearRect(0, 0, SIZE, SIZE);
      ctx.strokeStyle = lineColor;
      ctx.lineWidth = 1;
      for (let g = 0; g <= SIZE; g += 25) {
        ctx.beginPath(); ctx.moveTo(g, 0); ctx.lineTo(g, SIZE); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(0, g); ctx.lineTo(SIZE, g); ctx.stroke();
      }
      ctx.save();
      ctx.setLineDash([6, 6]);
      ctx.strokeStyle = "rgba(140, 146, 165, .55)";
      ctx.lineWidth = 6;
      ctx.lineCap = "round";
      targetActions.forEach((action) => {
        if (action.type !== "move" || !action.pen) return;
        const a = toScreen(action.from); const b = toScreen(action.to);
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      });
      ctx.restore();
      ctx.lineWidth = 3;
      ctx.lineCap = "round";
      [...drawn, ...(partial ? [partial] : [])].forEach((segment) => {
        const a = toScreen(segment.from); const b = toScreen(segment.to);
        ctx.strokeStyle = segment.color === "#7258e8" ? accent : segment.color;
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      });
      const p = toScreen(turtle);
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate((-turtle.heading * Math.PI) / 180);
      ctx.fillStyle = "#2f9e63";
      ctx.strokeStyle = "#1d6b42";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(13, 0); ctx.lineTo(-8, 8); ctx.lineTo(-4, 0); ctx.lineTo(-8, -8); ctx.closePath();
      ctx.fill(); ctx.stroke();
      ctx.restore();
    }

    function resetCanvas() {
      animId += 1;
      drawn = [];
      turtle = { x: level.start[0], y: level.start[1], heading: 0 };
      paint();
    }

    // rAF fon/yaşirin oynada tōxtab qolişi mumkin — zaxira taymer bilan
    const frameWait = () => new Promise((resolve) => {
      let done = false;
      const step = () => { if (!done) { done = true; resolve(); } };
      requestAnimationFrame(step);
      setTimeout(step, 50);
    });

    async function animate(actionList) {
      animId += 1;
      const myAnim = animId;
      drawn = [];
      turtle = { x: level.start[0], y: level.start[1], heading: 0 };
      const totalDistance = actionList.reduce((sum, a) => sum + (a.type === "move" ? Math.abs(Math.hypot(a.to.x - a.from.x, a.to.y - a.from.y)) : 0), 0);
      const speed = Math.max(320, totalDistance / 5); // px/s
      const turnCount = actionList.filter((a) => a.type === "turn").length;
      const turnTime = Math.max(15, Math.min(110, 2500 / Math.max(1, turnCount)));
      for (const action of actionList) {
        if (myAnim !== animId) return false;
        if (reducedMotion) {
          if (action.type === "move") { if (action.pen) drawn.push(action); turtle = { ...turtle, ...action.to }; }
          else turtle.heading = action.to;
          continue;
        }
        const duration = action.type === "move" ? (Math.hypot(action.to.x - action.from.x, action.to.y - action.from.y) / speed) * 1000 : turnTime;
        const begin = performance.now();
        for (;;) {
          await frameWait();
          if (myAnim !== animId) return false;
          const progress = Math.min(1, (performance.now() - begin) / Math.max(duration, 1));
          if (action.type === "move") {
            const point = { x: action.from.x + (action.to.x - action.from.x) * progress, y: action.from.y + (action.to.y - action.from.y) * progress };
            turtle = { ...turtle, ...point };
            paint(action.pen ? { from: action.from, to: point, color: action.color } : null);
          } else {
            turtle.heading = action.from + (action.to - action.from) * progress;
            paint();
          }
          if (progress >= 1) break;
        }
        if (action.type === "move" && action.pen) drawn.push(action);
      }
      paint();
      return myAnim === animId;
    }

    async function draw() {
      message.className = "game-message";
      message.textContent = "";
      if (!editor.value.trim()) { message.className = "game-message error"; message.textContent = t("errEmpty"); return; }
      let actionList;
      try {
        actionList = runTurtle(editor.value, level.start);
      } catch (error) {
        message.className = "game-message error";
        message.textContent = error.message;
        return;
      }
      drawButton.disabled = true;
      const completed = await animate(actionList);
      drawButton.disabled = false;
      if (!completed) return;
      const userPoints = samplePoints(actionList);
      const ok = coverage(targetPoints, userPoints) >= 0.98 && coverage(userPoints, targetPoints) >= 0.98;
      if (ok) {
        const lines = codeLines(editor.value);
        const best = codeLines(level.solution);
        message.className = "game-message success";
        message.textContent = t("match", { n: lines });
        finish(lines <= best ? 3 : lines <= best + 3 ? 2 : 1, t("match", { n: lines }));
      } else {
        failures += 1;
        message.className = "game-message error";
        message.textContent = t("noMatch");
        if (failures >= 3) solutionButton.hidden = false;
      }
    }

    editor.addEventListener("keydown", (event) => {
      if (event.key === "Tab") {
        event.preventDefault();
        const { selectionStart, selectionEnd, value } = editor;
        editor.value = `${value.slice(0, selectionStart)}    ${value.slice(selectionEnd)}`;
        editor.selectionStart = editor.selectionEnd = selectionStart + 4;
      } else if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
        event.preventDefault();
        draw();
      }
    });
    drawButton.addEventListener("click", draw);
    clearButton.addEventListener("click", () => { editor.value = level.starter; message.textContent = ""; resetCanvas(); });
    solutionButton.addEventListener("click", () => { editor.value = level.solution; editor.focus(); });
    paint();
    cleanup = () => { animId += 1; };
  }

  // ---------------------------------------------------------------- işga tuşiriş
  const GAMES = { robot: robotGame, types: typesGame, trace: traceGame, bug: bugGame, turtle: turtleGame };
  // games-extra.js dagi qōşimça ōyinlar: har biri (api, darajaIndeksi, sarlavha) qabul qiladi
  const api = {
    LANG, L, el, fmt, sleep, shuffle, reducedMotion, stage, codeBlock, finish,
    setCleanup: (fn) => { cleanup = fn; },
  };
  Object.entries(window.YD_EXTRA_GAMES || {}).forEach(([name, game]) => {
    GAMES[name] = (index, header) => game(api, index, header);
  });
  if (!GAMES[slug]) return;
  const saved = levelStars(slug);
  let firstOpen = 0;
  while (firstOpen < levelCount - 1 && saved[firstOpen]) firstOpen += 1;
  startLevel(firstOpen);
})();
