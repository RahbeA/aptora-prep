// Desmos calculator, hosted in a same-origin frame page (/api/learning/embed/desmos/).
// Only this page's CSP allows 'unsafe-eval', which Desmos's calculator.js needs. The API key is never
// stored here: the parent app page (frontend DesmosFrame) sends it in an "init" message.
//
// Messages (all carry source: "aptora-desmos"; both sides check origin and source window):
//   parent -> frame  init {apiKey, mode: "test"|"lesson", calc: "graphing"|"scientific", tag?, state?, preset?, storageKey?}
//                    load {tag, state}   switch {calc}   check {id, check}   resize   flush
//   frame -> parent  ready   loaded {calc}   error {reason}   state {tag, state}   checked {id, ok}
(function () {
  "use strict";
  var NS = "aptora-desmos";
  var VERSION = "v1.11";
  var MAX_STATE = 200000; // characters of JSON; a bigger graph isn't saved
  var origin = window.location.origin;
  var root = document.getElementById("calculator");
  var statusEl = document.getElementById("status");
  var tooLargeEl = document.getElementById("toolarge");
  var calc = null;
  var kind = "graphing";
  var tag = "";
  var storageKey = "";
  var preset = null;
  var graphKeep = null; // the graph while the scientific calculator is showing
  var started = false;
  var pending = null; // debounce timer for "state" messages
  var quiet = false; // true while we load a state ourselves, so it isn't echoed back as a change

  function post(type, extra) {
    if (window.parent === window) return;
    var msg = { source: NS, type: type };
    for (var k in extra || {}) msg[k] = extra[k];
    window.parent.postMessage(msg, origin);
  }

  function status(text) {
    statusEl.textContent = text;
    statusEl.hidden = !text;
  }

  // Configured like the official testing builds: no notes, folders, images, links or account features.
  function options() {
    if (kind === "scientific") return { links: false, border: false, language: "en" };
    return {
      keypad: true,
      expressions: true,
      settingsMenu: false,
      zoomButtons: true,
      expressionsTopbar: true,
      border: false,
      autosize: true,
      language: "en",
      links: false,
      pasteGraphLink: false,
      notes: false,
      folders: false,
      images: false,
    };
  }

  // The graph, or undefined when it's over MAX_STATE: then nothing is saved (the last saved graph stays, rather
  // than being cleared) and the student sees why.
  function currentState() {
    if (!calc || kind !== "graphing") return null;
    var st = calc.getState();
    var big = JSON.stringify(st).length > MAX_STATE; // counts characters, like the server's json.dumps(ensure_ascii=False)
    if (tooLargeEl) tooLargeEl.hidden = !big;
    return big ? undefined : st;
  }

  function flush() {
    if (pending === null) return;
    clearTimeout(pending);
    pending = null;
    if (kind !== "graphing") return;
    var st = currentState();
    if (st === undefined) return;
    if (storageKey) {
      try {
        sessionStorage.setItem(storageKey + ":" + tag, JSON.stringify(st));
      } catch (e) {
        /* storage full or blocked: the calculator still works */
      }
    }
    post("state", { tag: tag, state: st });
  }

  // The parent removed the frame (left the section or the page): save what's pending before it goes.
  window.addEventListener("pagehide", flush);

  function changed() {
    if (quiet) return;
    if (pending !== null) clearTimeout(pending);
    pending = setTimeout(function () {
      pending = 0; // non-null so flush runs
      flush();
    }, 600);
  }

  function applyPreset() {
    if (!preset) return;
    if (Array.isArray(preset.expressions) && preset.expressions.length) calc.setExpressions(preset.expressions);
    var v = preset.viewport;
    if (v && typeof v.xmin === "number") calc.setMathBounds({ left: v.xmin, right: v.xmax, bottom: v.ymin, top: v.ymax });
  }

  function loadState(st) {
    if (!calc || kind !== "graphing") return;
    quiet = true;
    try {
      if (st && typeof st === "object") calc.setState(st, { allowUndo: false });
      else {
        calc.setBlank({ allowUndo: false });
        applyPreset();
      }
    } catch (e) {
      calc.setBlank({ allowUndo: false });
      applyPreset();
    }
    quiet = false;
  }

  function create(initialState) {
    if (calc) {
      flush();
      calc.destroy();
      calc = null;
    }
    root.textContent = "";
    var el = document.createElement("div");
    el.style.width = "100%";
    el.style.height = "100%";
    root.appendChild(el);
    calc = kind === "scientific" ? window.Desmos.ScientificCalculator(el, options()) : window.Desmos.GraphingCalculator(el, options());
    if (kind === "graphing") {
      loadState(initialState);
      calc.observeEvent("change", changed);
    }
    status("");
    post("loaded", { calc: kind });
  }

  function savedState() {
    if (!storageKey) return null;
    try {
      var raw = sessionStorage.getItem(storageKey + ":" + tag);
      return raw ? JSON.parse(raw) : null;
    } catch (e) {
      return null;
    }
  }

  function load(d) {
    if (started) return;
    started = true;
    var apiKey = d.apiKey;
    if (!apiKey || !/^[A-Za-z0-9]+$/.test(apiKey)) {
      status("The calculator isn't available right now.");
      post("error", { reason: "no-key" });
      return;
    }
    kind = d.calc === "scientific" ? "scientific" : "graphing";
    tag = typeof d.tag === "string" ? d.tag : "";
    storageKey = typeof d.storageKey === "string" ? d.storageKey.slice(0, 100) : "";
    preset = d.preset && typeof d.preset === "object" ? d.preset : null;
    var s = document.createElement("script");
    s.src = "https://www.desmos.com/api/" + VERSION + "/calculator.js?apiKey=" + encodeURIComponent(apiKey);
    s.async = true;
    s.onload = function () {
      try {
        if (kind === "scientific") graphKeep = d.state || savedState();
        create(d.state || savedState());
      } catch (e) {
        status("The calculator couldn't start. Reload the page to try again.");
        post("error", { reason: "start" });
      }
    };
    s.onerror = function () {
      status("The calculator couldn't load. Check your connection, then reload the page.");
      post("error", { reason: "load" });
    };
    document.head.appendChild(s);
  }

  // ---------- Checks (lesson blocks): read the calculator's own expressions ----------

  function helperValues(latexes, done) {
    var helpers = latexes.map(function (l) {
      return calc.HelperExpression({ latex: l });
    });
    // Helpers evaluate asynchronously; give them a moment, then read.
    setTimeout(function () {
      done(
        helpers.map(function (h) {
          var v = h.numericValue;
          return typeof v === "number" && isFinite(v) ? v : null;
        })
      );
    }, 400);
  }

  function near(a, b, tol) {
    return a !== null && Math.abs(a - b) <= tol;
  }

  function runCheck(id, check) {
    if (!calc || kind !== "graphing" || !check) return post("checked", { id: id, ok: false });
    var tol = typeof check.tol === "number" ? check.tol : 0.01;
    var exprs = calc.getExpressions().filter(function (e) {
      return e.type === "expression" && typeof e.latex === "string" && e.latex.trim();
    });
    if (check.kind === "point") {
      // Passes when one of the student's expressions is a point at (x, y).
      var lat = [];
      exprs.forEach(function (e) {
        lat.push("\\left(" + e.latex + "\\right).x", "\\left(" + e.latex + "\\right).y");
      });
      if (!lat.length) return post("checked", { id: id, ok: false });
      helperValues(lat, function (v) {
        var ok = false;
        for (var i = 0; i < v.length; i += 2) if (near(v[i], check.x, tol) && near(v[i + 1], check.y, tol)) ok = true;
        post("checked", { id: id, ok: ok });
      });
    } else if (check.kind === "value") {
      // Passes when the expression (e.g. a variable the student defined) evaluates to `equals`.
      helperValues([String(check.latex || "")], function (v) {
        post("checked", { id: id, ok: near(v[0], check.equals, tol) });
      });
    } else {
      post("checked", { id: id, ok: false });
    }
  }

  window.addEventListener("message", function (event) {
    // Only the app page that embeds this frame, on this origin, may talk to it.
    if (event.origin !== origin || event.source !== window.parent) return;
    var d = event.data;
    if (!d || d.source !== NS) return;
    if (d.type === "init") load(d);
    else if (!calc) return;
    else if (d.type === "load") {
      flush();
      if (tooLargeEl) tooLargeEl.hidden = true; // a new question's graph starts with no warning
      tag = typeof d.tag === "string" ? d.tag : "";
      if (kind === "graphing") loadState(d.state || savedState());
      else graphKeep = d.state || savedState();
    } else if (d.type === "switch") {
      var next = d.calc === "scientific" ? "scientific" : "graphing";
      if (next === kind) return;
      flush();
      if (tooLargeEl) tooLargeEl.hidden = true; // shown again on the next change if the graph is still too large
      if (next === "scientific") graphKeep = calc.getState(); // in memory only, so even a too-large graph survives
      var keep = next === "graphing" ? graphKeep : null;
      kind = next;
      create(keep);
    } else if (d.type === "check") runCheck(d.id, d.check);
    else if (d.type === "refused") {
      if (tooLargeEl && d.tag === tag) tooLargeEl.hidden = false; // the server said this graph is too big to keep
    }
    else if (d.type === "flush") flush();
    else if (d.type === "resize" && calc.resize) calc.resize();
  });

  if (window.parent === window) status("This calculator opens inside Aptora.");
  else post("ready");
})();
