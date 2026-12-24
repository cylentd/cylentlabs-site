/* The chapter rail: follows body[data-reading] (set by chapters.js) to mark the chapter being read, names it on the
   phone pill, and opens and closes the pill's list. It also marks html[data-scrolling] while the page moves, until
   --t-chrome-back after it stops, so the phone's corner chrome (this pill, the back-to-top button) can step aside the
   way a phone browser's toolbar does. rail.css and chapters.css keep it shown while open or focused. */
(() => {
  const rail = document.querySelector(".rail");
  if (!rail) return;
  const pill = rail.querySelector(".rail__pill"), now = rail.querySelector(".rail__now"), links = [...rail.querySelectorAll(".rail__list a")];
  const label = now.textContent;

  const mark = () => {
    const id = document.body.dataset.reading;
    let lit = null;
    links.forEach((a) => {
      const on = a.dataset.for === id;
      if (on) { a.setAttribute("aria-current", "true"); lit = a; } else a.removeAttribute("aria-current");
    });
    now.textContent = lit ? lit.textContent : label;
    pill.style.cssText = lit ? lit.style.cssText : "";
    if (id === "hero") close();
  };
  const close = () => pill.setAttribute("aria-expanded", "false");

  pill.addEventListener("click", () => pill.setAttribute("aria-expanded", String(pill.getAttribute("aria-expanded") !== "true")));
  links.forEach((a) => a.addEventListener("click", close));
  document.addEventListener("click", (e) => { if (!rail.contains(e.target)) close(); });
  // Escape closes the open list; focus inside it would be left on a hidden link, so it goes back to the pill
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape" || pill.getAttribute("aria-expanded") !== "true") return;
    const inside = rail.contains(document.activeElement);
    close();
    if (inside) pill.focus();
  });
  // it names the project being read, so it leaves once the newest note fills the screen's upper part, and stays gone
  // for the footer, whose wordmark sits where the phone pill does
  const NOTE_UP = "0px 0px -45% 0px"; // the note counts from just above the middle, when the last project is nearly gone
  const past = new Set();
  const leave = (q, rootMargin) => {
    const box = document.querySelector(q);
    if (box) new IntersectionObserver(([e]) => {
      e.isIntersecting ? past.add(q) : past.delete(q);
      rail.classList.toggle("is-off", past.size > 0);
      if (past.size) close();
    }, { rootMargin }).observe(box);
  };
  leave(".notes", NOTE_UP);
  leave(".foot", "0px");
  // the page is moving: mark it, and unmark it once it has been still for --t-chrome-back
  const root = document.documentElement;
  const back = parseFloat(getComputedStyle(root).getPropertyValue("--t-chrome-back"));
  let still = 0;
  addEventListener("scroll", () => {
    if (!("scrolling" in root.dataset)) root.dataset.scrolling = "";
    clearTimeout(still);
    still = setTimeout(() => delete root.dataset.scrolling, back);
  }, { passive: true });
  new MutationObserver(mark).observe(document.body, { attributes: true, attributeFilter: ["data-reading"] });
  mark();
})();
