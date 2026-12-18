// Desmos graphing calculator, hosted in a same-origin iframe page (/api/learning/embed/desmos/).
// Only this page's CSP allows 'unsafe-eval', which Desmos's calculator.js needs. The API key is never
// stored here: the parent app page (frontend DesmosCalculator) sends it in an "init" message.
(function () {
  "use strict";
  var NS = "aptora-desmos";
  var VERSION = "v1.11";
  var origin = window.location.origin;
  var calculator = null;
  var storageKey = "";
  var started = false;
  var statusEl = document.getElementById("status");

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

  function save() {
    if (!calculator || !storageKey) return;
    try {
      sessionStorage.setItem(storageKey, JSON.stringify(calculator.getState()));
    } catch (e) {
      /* storage full or blocked: the calculator still works */
    }
  }

  function create(options) {
    calculator = window.Desmos.GraphingCalculator(document.getElementById("calculator"), {
      keypad: true,
      expressions: true,
      settingsMenu: false,
      zoomButtons: true,
      border: false,
      autosize: true,
      language: "en",
      // ACT and SAT style: no account features, no links out of the test.
      links: false,
      pasteGraphLink: false,
      degreeMode: Boolean(options && options.degreeMode),
    });
    if (storageKey) {
      try {
        var saved = sessionStorage.getItem(storageKey);
        if (saved) calculator.setState(JSON.parse(saved), { allowUndo: false });
      } catch (e) {
        /* a bad saved state just starts blank */
      }
      calculator.observeEvent("change", save);
    }
    status("");
    post("loaded");
  }

  function load(apiKey, options) {
    if (started) return;
    started = true;
    if (!apiKey || !/^[A-Za-z0-9]+$/.test(apiKey)) {
      status("The calculator isn't available right now.");
      post("error", { reason: "no-key" });
      return;
    }
    var s = document.createElement("script");
    s.src = "https://www.desmos.com/api/" + VERSION + "/calculator.js?apiKey=" + encodeURIComponent(apiKey);
    s.async = true;
    s.onload = function () {
      try {
        create(options);
      } catch (e) {
        status("The calculator couldn't start.");
        post("error", { reason: "start" });
      }
    };
    s.onerror = function () {
      status("The calculator couldn't load. Check your connection.");
      post("error", { reason: "load" });
    };
    document.head.appendChild(s);
  }

  window.addEventListener("message", function (event) {
    // Only the app page that embeds this frame, on this origin, may talk to it.
    if (event.origin !== origin || event.source !== window.parent) return;
    var d = event.data;
    if (!d || d.source !== NS) return;
    if (d.type === "init") {
      storageKey = typeof d.storageKey === "string" ? d.storageKey.slice(0, 100) : "";
      load(d.apiKey, d.options);
    } else if (d.type === "resize" && calculator) {
      calculator.resize();
    } else if (d.type === "reset" && calculator) {
      calculator.setBlank();
    }
  });

  if (window.parent === window) {
    status("This calculator opens inside Aptora.");
  } else {
    post("ready");
  }
})();
