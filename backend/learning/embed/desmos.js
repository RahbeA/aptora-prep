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
  var PRESET = "aptora-preset-";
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
    if (Array.isArray(preset.expressions) && preset.expressions.length) {
      // Preset lines get ids of their own, so checks can tell them from the student's work.
      calc.setExpressions(
        preset.expressions.map(function (e, i) {
          var o = { id: PRESET + i, latex: String(e.latex || "") };
          if (e.color) o.color = e.color;
          return o;
        })
      );
    }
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
    var read = function () {
      return helpers.map(function (h) {
        var v = h.numericValue;
        return typeof v === "number" && isFinite(v) ? v : null;
      });
    };
    // Helpers evaluate asynchronously, and later than usual while the graph is busy: poll until every value
    // is in (or 2.5 s pass; expressions with no number, like a line's ".x", never fill in).
    var started = Date.now();
    (function poll() {
      var v = read();
      var waited = Date.now() - started;
      if (waited >= 2500 || (waited >= 300 && v.every(function (n) { return n !== null; }))) return done(v);
      setTimeout(poll, 100);
    })();
  }

  function near(a, b, tol) {
    return a !== null && Math.abs(a - b) <= tol;
  }

  // Put numbers in for x and y (the variables, not letters inside commands like \max or \exp).
  function subst(latex, x, y) {
    return latex.replace(/\\[a-zA-Z]+|[xy](?!_)/g, function (t) {
      if (t.charAt(0) === "\\") return t;
      return "\\left(" + String(t === "x" ? x : y) + "\\right)";
    });
  }

  // "a=b" -> ["a", "b"]; anything without exactly one "=" (or with an inequality) -> null.
  function sides(latex) {
    if (/\\(?:le|ge|leq|geq|lt|gt)(?![a-zA-Z])|<|>/.test(latex)) return null; // not \left
    var parts = latex.split("=");
    return parts.length === 2 && parts[0].trim() && parts[1].trim() ? parts : null;
  }

  function squash(latex) {
    return String(latex || "").replace(/\\left|\\right|\s+/g, "");
  }

  // LaTeX in one spelling: no \left/\right or spaces, \cdot and * dropped, x^{2} as x^2, \le as \leq.
  function canon(latex) {
    var s = squash(latex).replace(/\\cdot|\*/g, "").replace(/\\le(?![a-zA-Z])/g, "\\leq").replace(/\\ge(?![a-zA-Z])/g, "\\geq");
    var prev;
    do {
      prev = s;
      s = s.replace(/([\^_])\{([A-Za-z0-9.])\}/g, "$1$2");
    } while (s !== prev);
    return s;
  }

  function presetLatex() {
    return calc.getExpressions().filter(function (e) {
      return String(e.id || "").indexOf(PRESET) === 0 && typeof e.latex === "string";
    }).map(function (e) {
      return e.latex;
    });
  }

  // The student's own lines: not the preset ones, and not a preset line typed again (that's no work done).
  function studentWork() {
    var all = calc.getExpressions().filter(function (e) {
      return e.type === "expression" && typeof e.latex === "string" && e.latex.trim();
    });
    var presets = presetLatex().map(canon);
    return all.filter(function (e) {
      return String(e.id || "").indexOf(PRESET) !== 0 && presets.indexOf(canon(e.latex)) < 0;
    });
  }

  // "(7,16)" typed as a point.
  function isPoint(latex) {
    return /^\((?!.*=).*,.*\)$/.test(squash(latex));
  }

  // "k=-2" (a slider or a constant): its number, as latex. x and y aren't constants.
  function assigned(latex) {
    var m = squash(latex).match(/^([a-wzA-Z](?:_\{?[a-zA-Z0-9]+\}?)?)=(-?(?:\d+\.?\d*|\.\d+))$/);
    return m ? m[2] : null;
  }

  var XS = [-1.7, -0.6, 0.45, 1.3, 2.2];
  var YS = [0.8, -1.3, 1.9, -0.4, 2.7];

  // lhs - rhs of an equation at each sample point, as latex.
  function eqSamples(sd) {
    return XS.map(function (x, i) {
      return "\\left(" + subst(sd[0], x, YS[i]) + "\\right)-\\left(" + subst(sd[1], x, YS[i]) + "\\right)";
    });
  }

  // True on the whole plane (like x=x or 0=0): zero at every sample that has a value.
  function identity(v) {
    var n = 0;
    for (var i = 0; i < v.length; i++) {
      if (v[i] === null) continue;
      n++;
      if (Math.abs(v[i]) > 1e-6) return false;
    }
    return n > 0;
  }

  // Equal at every sample (relative tolerance), or, for equations, proportional (k * answer, k not 0).
  // Samples where the answer itself is undefined are skipped; at least two must be left.
  function sameValues(a, b, proportional) {
    var k = null, used = 0;
    for (var i = 0; i < a.length; i++) {
      if (b[i] === null) continue;
      if (a[i] === null) return false;
      used++;
      if (!proportional) {
        if (Math.abs(a[i] - b[i]) > 1e-6 * Math.max(1, Math.abs(b[i]))) return false;
      } else if (Math.abs(b[i]) < 1e-9) {
        if (Math.abs(a[i]) > 1e-6) return false;
      } else {
        var r = a[i] / b[i];
        if (k === null) k = r;
        if (Math.abs(k) < 1e-9 || Math.abs(r - k) > 1e-6 * Math.max(1, Math.abs(k))) return false;
      }
    }
    return used >= 2;
  }

  // Practice, not scored: for launch a Desmos step only tells the student how they did. The result never reaches
  // the server or changes any state there, so the check (and its answer) can live in the lesson payload. A
  // server-graded version is post-launch.
  //
  // Lesson checks read the student's own expressions (not the preset ones, nor a preset retyped):
  //   point {x, y}: the one point the student typed is at (x, y) (typing several points to cover every answer
  //     choice doesn't count), or two different lines of theirs pass through it (not identities like x=x, not
  //     a preset line or a multiple of one, not a multiple of each other)
  //   value {equals} (or {latex, equals}): one of their expressions evaluates to the number, or a constant they
  //     set (a slider such as k = -2) has that value
  //   expression {latex}: their expressions of that shape are all the same function (y = ...) or the same
  //     equation as the answer (one per answer choice doesn't pass). A preset retyped in another spelling
  //     (spaces, \\left, x^{2} or x^2) isn't their work.
  function runCheck(id, check) {
    if (!calc || kind !== "graphing" || !check) return post("checked", { id: id, ok: false });
    var tol = typeof check.tol === "number" ? check.tol : 0.01;
    var mine = studentWork().map(function (e) {
      return e.latex;
    });
    var done = function (ok) {
      post("checked", { id: id, ok: !!ok });
    };
    if (check.kind === "point") {
      var x = Number(check.x), y = Number(check.y);
      if (mine.filter(isPoint).length > 1) return done(false);
      // Each line gives 3 + XS.length numbers: a point's .x and .y; an equation's lhs - rhs at (x, y), then at the
      // samples (to tell an identity, a copy or a multiple of another line apart). Unused slots are "0".
      var W = 3 + XS.length;
      var zeros = XS.map(function () { return "0"; });
      var lat = [];
      mine.forEach(function (l) {
        var sd = sides(l);
        lat.push(sd ? "0" : "\\left(" + l + "\\right).x", sd ? "0" : "\\left(" + l + "\\right).y");
        lat.push(sd ? "\\left(" + subst(sd[0], x, y) + "\\right)-\\left(" + subst(sd[1], x, y) + "\\right)" : "0");
        lat.push.apply(lat, sd ? eqSamples(sd) : zeros);
      });
      if (!lat.length) return done(false);
      var pre = presetLatex().map(sides).filter(Boolean);
      pre.forEach(function (sd) {
        lat.push.apply(lat, eqSamples(sd));
      });
      helperValues(lat, function (v) {
        var base = mine.length * W;
        var presetRows = pre.map(function (_, p) {
          return v.slice(base + p * XS.length, base + (p + 1) * XS.length);
        });
        // Two different lines through the point: not an identity, not a preset (or a multiple of one), and not
        // a multiple of each other.
        var lines = [];
        for (var i = 0; i < mine.length; i++) {
          var o = i * W, eq = sides(mine[i]);
          if (!eq && near(v[o], x, tol) && near(v[o + 1], y, tol)) return done(true);
          if (!eq || v[o + 2] === null || Math.abs(v[o + 2]) > tol) continue;
          var row = v.slice(o + 3, o + W);
          if (identity(row)) continue;
          var same = function (other) {
            return sameValues(row, other, true);
          };
          if (presetRows.some(same) || lines.some(same)) continue;
          lines.push(row);
        }
        done(lines.length >= 2);
      });
    } else if (check.kind === "value") {
      var want = Number(check.equals);
      var list = check.latex
        ? [String(check.latex)]
        : mine.filter(function (l) { return !sides(l); }).concat(mine.map(assigned).filter(function (v) { return v !== null; }));
      if (!list.length) return done(false);
      helperValues(list, function (v) {
        done(v.some(function (n) { return near(n, want, tol); }));
      });
    } else if (check.kind === "expression") {
      var ans = String(check.latex || "");
      var aSides = sides(ans);
      var lats = [], cands = [];
      var sample = function (expr, eq) {
        for (var i = 0; i < XS.length; i++) lats.push(eq ? "\\left(" + subst(eq[0], XS[i], YS[i]) + "\\right)-\\left(" + subst(eq[1], XS[i], YS[i]) + "\\right)" : subst(expr, XS[i], 0));
      };
      if (aSides) sample(null, aSides);
      else sample(ans, null);
      mine.forEach(function (l) {
        var sd = sides(l);
        if (aSides) {
          if (!sd) return;
          cands.push(l);
          sample(null, sd);
        } else {
          // A function answer: the student writes y = ... (or just the expression in x).
          var rhs = sd ? (/^\s*y\s*$/.test(sd[0]) ? sd[1] : /^\s*y\s*$/.test(sd[1]) ? sd[0] : null) : l;
          if (rhs === null) return;
          cands.push(l);
          sample(rhs, null);
        }
      });
      if (!cands.length) return done(false);
      // Every candidate must be the answer: typing all the answer choices doesn't pass.
      helperValues(lats, function (v) {
        var n = XS.length;
        var ref = v.slice(0, n);
        for (var c = 1; c <= cands.length; c++) if (!sameValues(v.slice(c * n, c * n + n), ref, !!aSides)) return done(false);
        done(true);
      });
    } else {
      done(false);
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
