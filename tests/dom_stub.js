// A small stand-in for the browser, put in front of a harness by tests/harness.py. It holds no expectations.
//   el(tag, more)  an element: classes, dataset, style, listeners; el.fire(type, event) calls them and returns the event
//   send(e, t, ev) the same, then window's listeners, as a bubbling event reaches them
//   page           selector -> element (or list, for querySelectorAll); anything not listed is absent
//   clock.now      what performance.now() reads, in ms
//   load(...names) evaluates the site's own scripts, in order
const fs = require("fs"), path = require("path"), src = process.argv[2], mode = process.argv[3] || "motion";
global.window = global;
const clock = { now: 0 };
Object.defineProperty(global, "performance", { value: { now: () => clock.now }, configurable: true });
const css = fs.readFileSync(path.join(src, "..", "css", "tokens.css"), "utf8"), TOK = {};
for (const m of css.matchAll(/(--[\w-]+):\s*([^;]+);/g)) if (!(m[1] in TOK)) TOK[m[1]] = m[2].trim();
global.getComputedStyle = (e) => ({ getPropertyValue: (n) => TOK[n] || "", objectPosition: (e.style && e.style.objectPosition) || "50% 50%" });
global.matchMedia = (q) => ({ matches: mode === "reduce" && q.includes("reduced-motion") });
global.innerWidth = 1280; global.innerHeight = 800; global.devicePixelRatio = 1; global.scrollY = 0;

// every drawing call on a 2D canvas, kept as [name, ...arguments] until cleared
const pen = (canvas) => {
  const own = { canvas, calls: [] };
  return new Proxy(own, {
    get: (o, k) => (k in o ? o[k] : (...a) => { if (k === "clearRect") o.calls = []; else o.calls.push([k, ...a]); }),
    set: (o, k, v) => { o[k] = v; return true; },
  });
};

function el(tag, more = {}) {
  const on = {}, classes = new Set(), vars = {};
  const e = {
    tag, dataset: {}, attrs: {}, childNodes: [], clientWidth: 1000, captured: 0,
    style: { setProperty: (k, v) => { vars[k] = v; }, getPropertyValue: (k) => vars[k] || "" },
    classList: { add: (c) => classes.add(c), remove: (c) => classes.delete(c), contains: (c) => classes.has(c),
      toggle: (c, want) => (want ? classes.add(c) : classes.delete(c)) },
    getAttribute: (k) => e.attrs[k], setAttribute: (k, v) => { e.attrs[k] = String(v); },
    addEventListener: (t, f) => { (on[t] = on[t] || []).push(f); },
    fire(t, ev = {}) {
      const event = { type: t, target: e, prevented: false, preventDefault() { event.prevented = true; }, stopPropagation() {}, ...ev };
      for (const f of on[t] || []) f(event);
      return event;
    },
    listens: () => Object.keys(on), click: () => e.fire("click"), focus: () => { e.focused = true; },
    setPointerCapture: () => { e.captured++; }, animate() {}, insertBefore() {}, append() {}, scrollIntoView: () => { e.scrolled = true; },
    replaceChildren: (...n) => { e.childNodes = n; }, getBoundingClientRect: () => ({ left: 0, top: 0, width: 1000, height: 800 }),
    querySelector: (s) => (page[s] === undefined ? null : [].concat(page[s])[0]), querySelectorAll: (s) => [].concat(page[s] || []),
    ...more,
  };
  if (tag === "canvas") { const p = pen(e); e.getContext = () => p; }
  return e;
}
const page = {}, root = el("html"), winHandlers = {};
global.addEventListener = (t, f) => { (winHandlers[t] = winHandlers[t] || []).push(f); };
global.removeEventListener = (t, f) => { winHandlers[t] = (winHandlers[t] || []).filter((g) => g !== f); };
global.document = Object.assign(el("document"), { documentElement: root, body: el("body"), createElement: (t) => el(t), getElementById: (id) => page[`#${id}`] || null });
const send = (e, t, ev) => { const event = e.fire(t, ev); for (const f of winHandlers[t] || []) f(event); return event; };
const load = (...names) => { for (const n of names) (0, eval)(fs.readFileSync(path.join(src, `${n}.js`), "utf8")); };
const say = (out) => console.log(JSON.stringify(out));
