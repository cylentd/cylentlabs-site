/* Chapters: the hero's helix, then one chapter per project. The active one is the last whose motif box (or clip, in
   a scene) has risen past 62% of the screen height; the field draws that shape inside the box and scrolls it with the page. */
window.LAB = window.LAB || {};
(() => {
  const L = window.LAB;
  const hero = document.querySelector(".helix__stage");
  if (!hero || !L.field) return;
  const stops = [{ id: "hero", box: hero }].concat(
    [...document.querySelectorAll(".chapter")].map((s) => {
      const id = s.dataset.stop, box = s.querySelector(".chapter__motif");
      // a scene's box runs up behind its clip: the clip's own top brings the dots in, and the shape keeps clear of it
      return s.dataset.scene ? { id, box, cue: s.querySelector(".chapter__shows"), clip: s.querySelector(".chapter__show") } : { id, box, cue: box };
    })
  );
  const LINE = 0.62;
  let active = -1, queued = false;

  const measure = (el) => { const r = el.getBoundingClientRect(); return { sx: r.left, sy: r.top + scrollY, sw: r.width, sh: r.height }; };
  const place = (s) => (s.clip ? Object.assign(measure(s.box), { hole: measure(s.clip) }) : measure(s.box));

  function update(remeasure) {
    queued = false;
    const line = innerHeight * LINE;
    let k = 0;
    stops.forEach((s, i) => { if (i && s.cue.getBoundingClientRect().top < line) k = i; });
    if (k !== active || remeasure) {
      active = k;
      document.body.dataset.active = stops[k].id;
      L.field.setStop(stops[k].id, place(stops[k]), -scrollY);
    } else L.field.setOffset(-scrollY);
  }
  const queue = (remeasure) => { if (!queued) { queued = true; requestAnimationFrame(() => update(remeasure === true)); } };
  addEventListener("scroll", queue, { passive: true });
  addEventListener("resize", queue); // the 62% line moves with the window height; the boxes only move on lab:layout
  // lab:layout: the boxes moved (field.js once a resize settles, built.js on a toggle). Re-measuring rebuilds the
  // shape, so cancelling the event tells field.js not to rebuild it a second time.
  addEventListener("lab:layout", (e) => { e.preventDefault(); queue(true); });
  // web fonts change the layout after first paint; measure the boxes again once they are in
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => queue(true));
  update(true);

})();
