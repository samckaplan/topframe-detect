/* topframe-detect UI — vanilla JS, no build step, no dependencies. */
(() => {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  const els = {
    input: $("#input"),
    wordCount: $("#word-count"),
    analyze: $("#btn-analyze"),
    sample: $("#btn-sample"),
    clear: $("#btn-clear"),
    kbd: $("#kbd-hint"),
    engine: $("#engine-text"),
    empty: $("#empty-state"),
    view: $("#view"),
    card: $("#score-card"),
    ring: $("#ring"),
    score: $("#score"),
    verdict: $("#verdict"),
    confidence: $("#confidence"),
    words: $("#words"),
    sentences: $("#sentences"),
    marker: $("#scale-marker"),
    signals: $("#signals"),
    suspects: $("#suspects"),
    modeChip: $("#mode-chip"),
    toast: $("#toast"),
  };

  const SAMPLE = [
    [
      "In today's fast-paced world, artificial intelligence has become a pivotal force in reshaping how",
      "organizations approach content creation. Furthermore, the integration of these systems into everyday",
      "workflows \u2014 from drafting emails to summarizing reports \u2014 has unlocked unprecedented levels of",
      "efficiency. Moreover, it is important to note that a comprehensive understanding of these tools is",
      "essential for fostering collaboration and driving innovation across teams.",
    ].join(" "),
    [
      "Additionally, businesses that embrace this transformative technology consistently report significant",
      "improvements in operational velocity. Consequently, the ability to leverage AI for routine tasks allows",
      "professionals to focus on higher-value strategic initiatives. Notably, this paradigm shift underscores",
      "the importance of developing a holistic approach to digital transformation.",
    ].join(" "),
  ].join("\n\n");

  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const isMac = /Mac|iPhone|iPad/.test(navigator.platform || "");

  const fmtInt = (n) => Number(n).toLocaleString("en-US");

  function tone(score) {
    if (score < 40) return "--green";
    if (score < 60) return "--amber";
    return "--red";
  }

  const cssVar = (name) =>
    getComputedStyle(document.documentElement).getPropertyValue(name).trim();

  let toastTimer = null;
  function toast(message) {
    els.toast.textContent = message;
    els.toast.hidden = false;
    requestAnimationFrame(() => els.toast.classList.add("is-on"));
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      els.toast.classList.remove("is-on");
      setTimeout(() => { els.toast.hidden = true; }, 220);
    }, 2400);
  }

  async function api(path, body) {
    const response = await fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(payload.error || response.statusText);
    return payload;
  }

  function countWords() {
    els.wordCount.textContent = fmtInt((els.input.value.match(/\S+/g) || []).length);
  }

  function animateNumber(to) {
    if (reducedMotion) { els.score.textContent = to.toFixed(1); return; }
    const start = performance.now();
    const duration = 720;
    const step = (now) => {
      const p = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - p, 3);
      els.score.textContent = p >= 1 ? to.toFixed(1) : (to * eased).toFixed(1);
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  function fmtValue(value) {
    const abs = Math.abs(value);
    if (abs >= 1000) return fmtInt(value);
    if (abs >= 10) return value.toFixed(1);
    return value.toFixed(2);
  }

  function renderReport(report) {
    els.empty.hidden = true;
    els.view.hidden = false;

    const score = report.score || 0;
    const color = cssVar(tone(score));
    els.card.style.setProperty("--score-color", color);
    els.verdict.textContent = report.verdict;
    els.verdict.style.color = color;
    els.confidence.textContent = (report.confidence * 100).toFixed(0) + "%";
    els.words.textContent = fmtInt(report.words);
    els.sentences.textContent = fmtInt(report.sentences);

    const circumference = 2 * Math.PI * 66;
    els.ring.style.strokeDasharray = String(circumference);
    els.ring.style.strokeDashoffset = String(circumference * (1 - score / 100));
    animateNumber(score);
    els.marker.style.left = Math.max(0, Math.min(100, score)) + "%";

    els.modeChip.hidden = false;
    els.modeChip.textContent = "detect";
    renderSignals(report.signals || []);
    renderSuspects(report.suspects || []);
    $(".results-body").scrollTop = 0;
  }

  function renderSignals(signals) {
    els.signals.innerHTML = "";
    for (const signal of signals) {
      const dir = signal.ai_ness >= 0.6 ? "ai" : signal.ai_ness <= 0.4 ? "human" : "mixed";
      const li = document.createElement("li");
      li.className = "signal";
      li.dataset.dir = dir;
      li.title = signal.ai_ness.toFixed(2) + " toward the model end of the scale";

      const label = document.createElement("span");
      label.className = "s-label";
      label.textContent = signal.label;

      const bar = document.createElement("span");
      bar.className = "s-bar";
      const fill = document.createElement("i");
      bar.appendChild(fill);

      const value = document.createElement("span");
      value.className = "s-value";
      value.textContent = fmtValue(signal.value);
      const unit = document.createElement("em");
      unit.textContent = signal.unit;
      value.appendChild(unit);

      const weight = document.createElement("span");
      weight.className = "s-weight";
      weight.textContent = Math.round(signal.weight * 100) + "%";

      li.append(label, bar, value, weight);
      els.signals.appendChild(li);

      if (reducedMotion) fill.style.width = signal.ai_ness * 100 + "%";
      else requestAnimationFrame(() => { fill.style.width = signal.ai_ness * 100 + "%"; });
    }
  }

  function renderSuspects(suspects) {
    els.suspects.innerHTML = "";
    for (const suspect of suspects) {
      const li = document.createElement("li");
      li.className = "suspect";
      li.tabIndex = 0;
      li.setAttribute("role", "button");
      li.setAttribute("aria-label", "Locate this sentence in the editor");

      const quote = document.createElement("blockquote");
      quote.textContent = "\u201c" + suspect.text + "\u201d";

      const chips = document.createElement("div");
      chips.className = "chips";
      for (const reason of suspect.reasons) {
        const chip = document.createElement("span");
        chip.className = "chip warn";
        chip.textContent = reason;
        chips.appendChild(chip);
      }

      li.append(quote, chips);
      const go = () => locate(suspect.text);
      li.addEventListener("click", go);
      li.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); }
      });
      els.suspects.appendChild(li);
    }
  }

  function locate(text) {
    const haystack = els.input.value;
    const index = haystack.indexOf(text);
    if (index < 0) { toast("That sentence is not in the editor any more."); return; }
    els.input.focus();
    els.input.setSelectionRange(index, index + text.length);
    const ratio = index / Math.max(1, haystack.length);
    els.input.scrollTop = Math.max(0, ratio * els.input.scrollHeight - els.input.clientHeight / 3);
    toast("Located in your text");
  }

  async function analyze() {
    const text = els.input.value;
    if (!text.trim()) { toast("Paste some text first."); return; }
    els.analyze.classList.add("is-busy");
    els.analyze.disabled = true;
    try {
      renderReport(await api("/api/detect", { text }));
    } catch (error) {
      toast(error.message);
    } finally {
      els.analyze.classList.remove("is-busy");
      els.analyze.disabled = false;
    }
  }

  function wire() {
    els.input.addEventListener("input", countWords);
    els.analyze.addEventListener("click", analyze);

    els.sample.addEventListener("click", () => {
      els.input.value = SAMPLE;
      countWords();
      els.input.focus();
      els.input.setSelectionRange(0, 0);
      els.input.scrollTop = 0;
    });

    els.clear.addEventListener("click", () => {
      els.input.value = "";
      countWords();
      els.input.focus();
      els.input.scrollTop = 0;
      els.view.hidden = true;
      els.empty.hidden = false;
    });

    document.addEventListener("keydown", (event) => {
      if ((event.metaKey || event.ctrlKey) && event.key === "Enter") {
        event.preventDefault();
        analyze();
      }
    });

    const onScroll = () => document.body.classList.toggle("is-scrolled", window.scrollY > 2);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    els.kbd.textContent = isMac ? "\u2318\u21b5" : "ctrl\u21b5";
  }

  async function health() {
    try {
      const response = await fetch("/api/health");
      const data = await response.json();
      els.engine.textContent = "py " + data.python + " \u00b7 " + data.rss_mb + " MB";
      els.engine.parentElement.title =
        "topframe-detect " + data.version + " \u00b7 running locally on Python " + data.python;
    } catch {
      els.engine.textContent = "offline";
      els.engine.style.color = "var(--red)";
    }
  }

  function demo() {
    const mode = new URLSearchParams(location.search).get("demo");
    if (!mode) return;
    els.input.value = SAMPLE;
    countWords();
    analyze();
  }

  wire();
  countWords();
  health();
  demo();
})();