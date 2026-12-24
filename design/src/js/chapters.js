/* Chapters: the hero's helix, one chapter per project, then the footer, where the dust falls into a black hole. The active one is the
   last whose motif box (or clip, in a scene) has come into view, past LINE of the screen height; the field draws that shape inside the box and scrolls it with the page. */
window.LAB = window.LAB || {};
(() => {
  const L = window.LAB;
  const hero = document.querySelector(".helix__stage");
  if (!hero || !L.field) return;
  const stops = [{ id: "hero", box: hero }].concat(
    [...document.querySelectorAll(".chapter")].map((s) => {
      const id = s.dataset.stop, box = s.querySelector(".chapter__motif"), name = s.querySelector(".chapter__head") || box;
      // a scene's box runs up behind its clip: the clip's own top brings the dots in, and the shape keeps clear of it
      return s.dataset.scene ? { id, box, name, cue: s.querySelector(".chapter__shows"), clip: s.querySelector(".chapter__show") } : { id, box, name, cue: box };
    })
  );
  const LINE = 0.9; // early, so a shape is ready by the time its place is up the screen, not an empty gap
  const end = L.shapes && L.shapes.foot && document.querySelector(".foot__sky");
  const END = 0.75; // of the screen, later than LINE: the last tool's shape is still leaving
  if (end) stops.push({ id: "foot", box: end, name: end, cue: end, line: END });
  const READ = 0.6; // the rail waits for a chapter's name to rise this far before it says that is the one being read
  const games = document.querySelector(".games"); // read between the hero and the first chapter, but the strand stays the shape
  let active = -1, queued = false;

  const measure = (el) => { const r = el.getBoundingClientRect(); return { sx: r.left, sy: r.top + scrollY, sw: r.width, sh: r.height }; };
  const place = (s) => (s.clip ? Object.assign(measure(s.box), { hole: measure(s.clip) }) : measure(s.box));

  function update(remeasure) {
    queued = false;
    let k = 0, read = 0;
    stops.forEach((s, i) => {
      const past = (el, line) => !i || el.getBoundingClientRect().top < innerHeight * line;
      if (past(s.cue, s.line || LINE)) k = i;
      if (past(s.name, READ)) read = i;
    });
    const at = !read && games && games.getBoundingClientRect().top < innerHeight * READ ? "games" : stops[read].id;
    if (document.body.dataset.reading !== at) document.body.dataset.reading = at;
    if (k !== active || remeasure) {
      active = k;
      document.body.dataset.active = stops[k].id;
      L.field.setStop(stops[k].id, place(stops[k]), -scrollY);
    } else L.field.setOffset(-scrollY);
  }
  const queue = (remeasure) => { if (!queued) { queued = true; requestAnimationFrame(() => update(remeasure === true)); } };
  addEventListener("scroll", queue, { passive: true });
  addEventListener("resize", queue); // the line moves with the window height; the boxes only move on lab:layout
  // lab:layout: the boxes moved (field.js once a resize settles, built.js on a toggle). Re-measuring rebuilds the
  // shape, so cancelling the event tells field.js not to rebuild it a second time.
  addEventListener("lab:layout", (e) => { e.preventDefault(); queue(true); });
  // web fonts change the layout after first paint; measure the boxes again once they are in
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => queue(true));
  update(true);

})();
