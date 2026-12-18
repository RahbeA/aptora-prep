/* Ace animation engine for aptoraprep.com
 * Rig = the official mascot geometry (frontend/src/components/Ace.tsx), never redrawn.
 * <ace-mascot mood="idle|happy|excited|curious|thinking|surprised|focused|proud|encouraging|sad|confused|sleepy|wave|cheer"
 *             onview="wave|point|cheer|..." dir="1|-1" (plays once when scrolled into view)
 *             intro="wave|hop|cheer|celebrate|nod|..." name="hero" track="true" interactive="true"></ace-mascot>
 * Student skin (color + accessory) is read from localStorage 'aptora-ace'; color="" accessory="" attrs override; skin="official" always renders the official rig colors.
 * window.AceEngine.emit('correct' | 'incorrect' | 'celebrate' | 'wave' | 'hop' | 'nod' | 'shake' | 'think' | 'point' | 'glance' | 'stretch' | 'perk', { target: 'hero', dir: 1 })
 */
(function () {
  if (window.AceEngine) return;
  const NS = 'http://www.w3.org/2000/svg';
  const reduced = () => window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = k => k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
  const env = (p, a = 0.15, b = 0.85) => p < a ? ease(p / a) : p > b ? 1 - ease((p - b) / (1 - b)) : 1;
  const rand = (a, b) => a + Math.random() * (b - a);

  const SKINS = { blue: ['#3478F6', '#2460D2'], teal: ['#14B8A6', '#0E8F82'], violet: ['#8B5CF6', '#6A3FD8'], coral: ['#F7735F', '#D8513D'], gold: ['#F2AE1C', '#C98606'], green: ['#22B35E', '#178A47'], navy: ['#3A5288', '#25375F'] };
  const ACC = {
    none: '',
    cap: '<rect x="88" y="34" width="64" height="20" rx="5" fill="#101C38"></rect><polygon points="120,16 182,34 120,52 58,34" fill="#101C38"></polygon><path d="M120 34 L170 42 L170 60" stroke="#F2AE1C" stroke-width="3" fill="none" stroke-linecap="round"></path><circle cx="170" cy="63" r="4" fill="#F2AE1C"></circle>',
    headphones: '<path d="M60 96 C60 26 180 26 180 96" stroke="#101C38" stroke-width="9" fill="none" stroke-linecap="round"></path><rect x="48" y="80" width="22" height="38" rx="10" fill="#101C38"></rect><rect x="170" y="80" width="22" height="38" rx="10" fill="#101C38"></rect>',
    glasses: '<circle cx="103" cy="99" r="16" stroke="#101C38" stroke-width="4" fill="none"></circle><circle cx="137" cy="99" r="16" stroke="#101C38" stroke-width="4" fill="none"></circle><path d="M119 97 L121 97" stroke="#101C38" stroke-width="4" stroke-linecap="round"></path>'
  };
  const readSkin = () => { try { return JSON.parse(localStorage.getItem('aptora-ace') || '{}') || {}; } catch (e) { return {}; } };
  const BASE = { tilt: 0, lift: 0, armL: 0, armR: 0, eyeS: 1, eyeL: 1, eyeR: 1, eyeX: 0, eyeY: 0, bob: 1, speed: 1 };
  const MOODS = {
    idle: {}, neutral: {}, wave: {}, cheer: { eyeS: 0.6, eyeY: -2 },
    happy: { eyeS: 0.55, eyeY: -3, armL: 10, armR: -10 },
    excited: { eyeS: 1.12, armL: 36, armR: -36, bob: 1.5, speed: 1.6 },
    curious: { tilt: -7, eyeL: 1.12, eyeR: 0.88, eyeX: 3 },
    thinking: { armR: -35, eyeX: 4, eyeY: -5, tilt: 3 }, think: { armR: -35, eyeX: 4, eyeY: -5, tilt: 3 },
    surprised: { eyeS: 1.3, armL: 22, armR: -22, lift: -4 },
    focused: { eyeS: 0.7, eyeY: 2, bob: 0.5 },
    proud: { eyeS: 0.5, eyeY: -4, lift: -3, armL: -6, armR: 6 },
    encouraging: { eyeS: 0.62, tilt: 4, armR: -58 },
    sad: { eyeS: 0.82, eyeY: 5, armL: 3, armR: -3, lift: 5, bob: 0.4, speed: 0.6 },
    confused: { tilt: 6, eyeL: 0.85, eyeR: 1.12, eyeX: -2 },
    sleepy: { eyeS: 0.16, eyeY: 3, bob: 0.6, speed: 0.45, lift: 2 }
  };

  function hopCurve(p, h = 28) {
    if (p < 0.18) { const k = p / 0.18; return { y: 3 * k, sy: 1 - 0.08 * k }; }
    if (p < 0.78) { const k = (p - 0.18) / 0.6, s = Math.sin(Math.PI * k); return { y: -h * s + 3 * (1 - k), sy: 1 + 0.05 * s }; }
    const k = (p - 0.78) / 0.22, s = Math.sin(Math.PI * k); return { y: 2 * s, sy: 1 - 0.07 * s };
  }

  // Each action: duration (s) and f(p, opts) -> additive offsets. mood/check are side effects on start.
  const ACTIONS = {
    hop: { d: 0.8, f: p => hopCurve(p) },
    perk: { d: 0.5, f: p => ({ y: -6 * Math.sin(Math.PI * p), eyeS: 1 + 0.08 * Math.sin(Math.PI * p) }) },
    wave: { d: 2.4, f: p => { const e = env(p); return { armR: e * (-134 + 16 * Math.sin(p * Math.PI * 7)), tilt: -2 * e, eyeS: 1 - 0.25 * e }; } },
    cheer: { d: 1.8, mood: 'happy', f: p => { const e = env(p, 0.12, 0.85); const h = p > 0.08 && p < 0.88 ? hopCurve(((p - 0.08) / 0.4) % 1, 22) : { y: 0, sy: 1 }; return { armL: 145 * e, armR: -145 * e, y: h.y, sy: h.sy }; } },
    nod: { d: 0.8, f: p => { const s = Math.max(0, Math.sin(4 * Math.PI * p)); return { y: 5 * s, eyeY: 3 * s }; } },
    shake: { d: 0.9, f: p => { const s = Math.sin(6 * Math.PI * p) * (1 - p); return { tilt: 6 * s, eyeX: -3 * s }; } },
    point: { d: 1.6, f: (p, o) => { const e = env(p, 0.18, 0.8), d = o.dir === -1 ? -1 : 1; return d > 0 ? { armR: -100 * e, eyeX: 5 * e, tilt: 3 * e } : { armL: 100 * e, eyeX: -5 * e, tilt: -3 * e }; } },
    glance: { d: 1.8, f: p => ({ eyeX: p < 0.45 ? -6 * env(p / 0.45, 0.3, 0.7) : 6 * env((p - 0.45) / 0.55, 0.3, 0.7) }) },
    stretch: { d: 1.8, f: p => { const e = env(p, 0.3, 0.7); return { armL: 160 * e, armR: -160 * e, sy: 1 + 0.04 * e, y: -3 * e, eyeS: 1 - 0.7 * e }; } },
    look: { d: 1.2, f: (p, o) => { const e = env(p, 0.2, 0.8); return { eyeX: (o.x || 0) * 7 * e, eyeY: (o.y || 0) * 6 * e }; } },
    think: { d: 2.2, mood: 'thinking', f: () => ({}) },
    correct: { d: 1.1, mood: 'happy', check: true, f: p => hopCurve(clamp(p / 0.75, 0, 1), 24) },
    incorrect: { d: 1.6, mood: 'sad', f: p => { const s = p < 0.5 ? Math.sin(6 * Math.PI * p) * (1 - 2 * p) : 0; return { tilt: 4 * s, eyeX: -2 * s }; } },
    celebrate: { d: 2.2, mood: 'proud', check: true, f: p => ACTIONS.cheer.f(clamp(p / 0.85, 0, 1)) }
  };

  const instances = new Set();
  let pointer = null, pointerAt = 0, last = 0, raf = 0;
  window.addEventListener('pointermove', e => { pointer = { x: e.clientX, y: e.clientY }; pointerAt = performance.now(); }, { passive: true });

  function loop(now) {
    raf = requestAnimationFrame(loop);
    const dt = Math.min(0.05, (now - (last || now)) / 1000); last = now;
    if (document.hidden) return;
    instances.forEach(a => a.visible && a.tick(now / 1000, dt));
  }

  class AceMascot extends HTMLElement {
    static get observedAttributes() { return ['mood', 'label', 'color', 'accessory', 'skin']; }
    constructor() {
      super();
      this.cur = { ...BASE }; this.actions = []; this.tempMood = null; this.tempUntil = 0;
      this.nextBlink = 0; this.blinkStart = -1; this.blinkDouble = false; this.nextIdle = 0; this.track = { x: 0, y: 0 };
      this.checkT = -1; this.visible = true; this.started = false;
      const s = document.createElementNS(NS, 'svg');
      s.setAttribute('viewBox', '0 0 240 240'); s.setAttribute('role', 'img'); s.setAttribute('width', '100%'); s.setAttribute('height', '100%'); s.setAttribute('style', 'display:block;width:100%;height:100%;overflow:visible');
      s.innerHTML = `<ellipse data-k="shadow" cx="120" cy="210" rx="59" ry="8" fill="#3478F6" opacity=".16"></ellipse>
<g data-k="rig"><rect data-k="legL" x="76" y="159" width="38" height="40" rx="19" fill="#2460D2"></rect><rect data-k="legR" x="126" y="159" width="38" height="40" rx="19" fill="#2460D2"></rect>
<rect data-k="armL" x="43" y="108" width="30" height="63" rx="15" fill="#3478F6"></rect><rect data-k="armR" x="167" y="108" width="30" height="63" rx="15" fill="#3478F6"></rect>
<rect data-k="body" x="62" y="48" width="116" height="138" rx="55" fill="#3478F6"></rect><rect x="77" y="70" width="86" height="61" rx="29" fill="#EDF3FF"></rect>
<g data-k="eyes"><ellipse data-k="eyeL" cx="103" cy="99" rx="6" ry="11" fill="#101C38"></ellipse><ellipse data-k="eyeR" cx="137" cy="99" rx="6" ry="11" fill="#101C38"></ellipse></g>
<g data-k="acc"></g><path data-k="check" pathLength="1" stroke-dasharray="1" stroke-dashoffset="0" d="M110 151 L119 158 L135 143" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none"></path></g>`;
      this.svg = s;
      this.el = {}; s.querySelectorAll('[data-k]').forEach(n => this.el[n.dataset.k] = n);
      this.onEmit = e => { const d = e.detail || {}; if (!d.target || d.target === this.getAttribute('name')) this.play(d.action, d); };
      this.onEnter = () => { if (this.interactive) { this.play('perk'); this.lookUntil = performance.now() / 1000 + 1.2; } };
      this.onSkin = () => this.applySkin();
      this.onClick = () => { if (this.interactive) this.play(['wave', 'hop', 'nod', 'glance'][Math.floor(Math.random() * 4)]); };
    }
    get interactive() { return this.getAttribute('interactive') !== 'false'; }
    get tracking() { return this.getAttribute('track') !== 'false'; }
    get mood() { return this.getAttribute('mood') || 'idle'; }
    set mood(v) { this.setAttribute('mood', v); }
    set intro(v) { this.setAttribute('intro', v); }
    connectedCallback() {
      this.svg.setAttribute('aria-label', this.getAttribute('label') || 'Ace, the Aptora mascot');
      if (!this.svg.parentNode) this.appendChild(this.svg);
      this.style.display = 'block'; this.style.width = '100%'; this.style.height = '100%';
      if (this.interactive) this.style.cursor = 'pointer';
      document.addEventListener('ace:emit', this.onEmit); window.addEventListener('ace:skin', this.onSkin); window.addEventListener('storage', this.onSkin); this.applySkin();
      this.addEventListener('pointerenter', this.onEnter); this.addEventListener('click', this.onClick);
      if ('ResizeObserver' in window) { this.ro = new ResizeObserver(() => { const b = this.getBoundingClientRect(); if (b.width) { this.svg.setAttribute('width', Math.round(b.width)); this.svg.setAttribute('height', Math.round(b.height || b.width)); this.svg.style.width = Math.round(b.width) + 'px'; this.svg.style.height = Math.round(b.height || b.width) + 'px'; } }); this.ro.observe(this); }
      if ('IntersectionObserver' in window) { this.io = new IntersectionObserver(es => es.forEach(x => { this.visible = x.isIntersecting; const ov = this.getAttribute('onview'); if (x.intersectionRatio >= 0.6 && ov && !this.viewed) { this.viewed = true; setTimeout(() => this.play(ov, { dir: Number(this.getAttribute('dir')) || 1 }), 300); } }), { threshold: [0, 0.6] }); this.io.observe(this); }
      instances.add(this); if (!raf) raf = requestAnimationFrame(loop);
      const t = performance.now() / 1000;
      this.nextBlink = t + rand(1.5, 4); this.nextIdle = t + rand(5, 9);
      this.checkT = t + 0.4;
      this.cur = { ...this.target(t) };
      const intro = this.getAttribute('intro') || (this.mood === 'wave' ? 'wave' : this.mood === 'cheer' ? 'cheer' : '');
      if (intro) setTimeout(() => this.play(intro), 350);
      this.tick(t, 0.016);
    }
    disconnectedCallback() {
      document.removeEventListener('ace:emit', this.onEmit); window.removeEventListener('ace:skin', this.onSkin); window.removeEventListener('storage', this.onSkin); this.removeEventListener('pointerenter', this.onEnter); this.removeEventListener('click', this.onClick);
      this.io && this.io.disconnect(); this.ro && this.ro.disconnect(); instances.delete(this);
      if (!instances.size) { cancelAnimationFrame(raf); raf = 0; last = 0; }
    }
    attributeChangedCallback(n, o, v) { if (n === 'color' || n === 'accessory' || n === 'skin') { this.applySkin(); return; } if (n === 'label' && this.svg) this.svg.setAttribute('aria-label', v); if (n === 'mood' && o && o !== v) { if (reduced()) { this.cur = { ...this.target(performance.now() / 1000) }; this.posed = false; this.tick(performance.now() / 1000, 0.016); } else if (v === 'wave' || v === 'cheer') this.play(v); } }
    play(name, opts = {}) {
      const A = ACTIONS[name]; if (!A) { if (MOODS[name]) this.setMood(name, opts.hold || 2000); return; }
      if (reduced()) { if (A.mood) this.setMood(A.mood, A.d * 1000 + 600); return; }
      const t = performance.now() / 1000;
      this.actions = this.actions.filter(a => a.name !== name);
      this.actions.push({ name, A, t0: t, opts });
      if (A.mood) this.setMood(A.mood, A.d * 1000 + 700);
      if (A.check) this.checkT = t + 0.15;
      this.nextIdle = t + A.d + rand(6, 11);
    }
    setMood(m, holdMs) { this.tempMood = m; this.tempUntil = performance.now() / 1000 + (holdMs || 2000) / 1000; }
    target(t) {
      const m = t < this.tempUntil && this.tempMood ? this.tempMood : this.mood;
      return { ...BASE, ...(MOODS[m] || {}) };
    }
    idleLife(t) {
      if (t < this.nextIdle || this.actions.length) return;
      const m = this.mood;
      if (m === 'sleepy' || m === 'sad' || m === 'focused') { this.nextIdle = t + rand(8, 14); return; }
      if (m === 'wave') { this.play('wave'); this.nextIdle = t + rand(6, 9); return; }
      const r = Math.random();
      this.play(r < 0.45 ? 'glance' : r < 0.65 ? 'perk' : r < 0.82 ? 'stretch' : m === 'cheer' || m === 'excited' ? 'hop' : 'nod');
      this.nextIdle = t + rand(7, 13);
    }
    tick(t, dt) {
      if (reduced() && this.posed) return;
      this.posed = true;
      this.idleLife(t);
      const tg = this.target(t), k = 1 - Math.exp(-dt * 9);
      for (const key in tg) this.cur[key] += (tg[key] - this.cur[key]) * k;
      const c = this.cur;
      const off = { y: 0, sy: 1, tilt: 0, armL: 0, armR: 0, eyeX: 0, eyeY: 0, eyeS: 1 };
      this.actions = this.actions.filter(a => {
        const p = (t - a.t0) / a.A.d; if (p >= 1) return false;
        const o = a.A.f(clamp(p, 0, 1), a.opts) || {};
        off.y += o.y || 0; off.sy *= o.sy || 1; off.tilt += o.tilt || 0; off.armL += o.armL || 0; off.armR += o.armR || 0;
        off.eyeX += o.eyeX || 0; off.eyeY += o.eyeY || 0; off.eyeS *= o.eyeS || 1; return true;
      });
      // float + breathe (matches the site's 3.6s float)
      this.phase = (this.phase || 0) + dt * c.speed * (Math.PI * 2 / 3.6);
      const fl = -4.5 * c.bob * (1 - Math.cos(this.phase));
      const breath = 1 + 0.012 * Math.sin(this.phase * 2);
      const sway = 2 * Math.sin(this.phase * 0.5);
      // eye tracking
      let tx = 0, ty = 0;
      const lookHold = this.lookUntil && t < this.lookUntil;
      if (this.tracking && pointer && !lookHold && performance.now() - pointerAt < 4000) {
        const b = this.getBoundingClientRect(), dx = pointer.x - (b.left + b.width / 2), dy = pointer.y - (b.top + b.height * 0.42), d = Math.hypot(dx, dy) || 1, s = Math.min(1, d / 200);
        tx = dx / d * 6 * s; ty = dy / d * 5 * s;
      }
      this.track.x += (tx - this.track.x) * (1 - Math.exp(-dt * 7)); this.track.y += (ty - this.track.y) * (1 - Math.exp(-dt * 7));
      // blink
      let blink = 1;
      if (t >= this.nextBlink && this.blinkStart < 0) { this.blinkStart = t; this.blinkDouble = Math.random() < 0.2; }
      if (this.blinkStart >= 0) {
        const bd = this.mood === 'sleepy' ? 0.5 : 0.16, total = this.blinkDouble ? bd * 2.2 : bd, p = (t - this.blinkStart) / bd;
        if (t - this.blinkStart > total) { this.blinkStart = -1; this.nextBlink = t + rand(2.4, 5.8); }
        else { const q = p % 1.1; blink = q < 1 ? 1 - 0.9 * Math.sin(Math.PI * clamp(q, 0, 1)) : 1; }
      }
      const y = fl + c.lift + off.y, sy = breath * off.sy, sx = 1 + (1 - sy) * 0.5, rot = c.tilt + off.tilt;
      const E = this.el;
      E.rig.setAttribute('transform', `translate(0 ${y.toFixed(2)}) rotate(${rot.toFixed(2)} 120 199) translate(120 199) scale(${sx.toFixed(4)} ${sy.toFixed(4)}) translate(-120 -199)`);
      E.armL.setAttribute('transform', `rotate(${(c.armL + off.armL + sway).toFixed(2)} 58 117)`);
      E.armR.setAttribute('transform', `rotate(${(c.armR + off.armR - sway).toFixed(2)} 182 117)`);
      const ex = clamp(c.eyeX + off.eyeX + this.track.x, -10, 10), ey = clamp(c.eyeY + off.eyeY + this.track.y, -8, 8);
      E.eyes.setAttribute('transform', `translate(${ex.toFixed(2)} ${ey.toFixed(2)})`);
      const es = c.eyeS * off.eyeS * blink;
      E.eyeL.setAttribute('transform', `translate(103 99) scale(1 ${(es * c.eyeL).toFixed(3)}) translate(-103 -99)`);
      E.eyeR.setAttribute('transform', `translate(137 99) scale(1 ${(es * c.eyeR).toFixed(3)}) translate(-137 -99)`);
      const sh = clamp(1 + y / 60, 0.6, 1.1);
      E.shadow.setAttribute('transform', `translate(120 210) scale(${sh.toFixed(3)} 1) translate(-120 -210)`);
      E.shadow.setAttribute('opacity', (0.16 * sh).toFixed(3));
      if (this.checkT >= 0) {
        const p = (t - this.checkT) / 0.7;
        if (p >= 0) { E.check.setAttribute('stroke-dashoffset', (1 - ease(clamp(p, 0, 1))).toFixed(3)); if (p >= 1) this.checkT = -1; }
        else if (p > -0.2) E.check.setAttribute('stroke-dashoffset', '1');
      }
    }
    applySkin() {
      if (!this.el) return;
      const official = this.getAttribute('skin') === 'official', s = official ? {} : readSkin();
      const c = SKINS[(!official && this.getAttribute('color')) || s.color] || SKINS.blue;
      const acc = ACC[(!official && this.getAttribute('accessory')) || s.accessory] || '';
      ['body', 'armL', 'armR', 'shadow'].forEach(k => this.el[k].setAttribute('fill', c[0]));
      ['legL', 'legR'].forEach(k => this.el[k].setAttribute('fill', c[1]));
      if (this.accKey !== acc) { this.el.acc.innerHTML = acc; this.accKey = acc; }
    }
    renderStatic() { this.el.check.setAttribute('stroke-dashoffset', '0'); }
  }
  if (!customElements.get('ace-mascot')) customElements.define('ace-mascot', AceMascot);

  window.AceEngine = {
    emit(action, opts = {}) { document.dispatchEvent(new CustomEvent('ace:emit', { detail: { ...opts, action } })); },
    react(correct, target) { this.emit(correct ? 'correct' : 'incorrect', { target }); },
    skins: SKINS, accessories: Object.keys(ACC), getSkin: readSkin,
    setSkin(s) { try { localStorage.setItem('aptora-ace', JSON.stringify(s || {})); } catch (e) {} window.dispatchEvent(new Event('ace:skin')); },
    moods: Object.keys(MOODS), actions: Object.keys(ACTIONS), instances
  };
})();
