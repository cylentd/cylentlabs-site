/* The portal (a ::cta with a picture under it): a plain click zooms into the picture at its --focus, as if walking
   through, then goes. A click meant for a new tab (Cmd, Ctrl, Shift, Alt, middle button) is left to the browser, and
   reduced motion is a plain link. Coming back with the back button shows the picture unzoomed again. */
(function () {
  "use strict";
  const GO_AFTER_MS = 900; // goes even if transitionend never fires; longer than lab.css's --t-enter zoom (600ms)

  document.querySelectorAll("[data-portal]").forEach(function (link) {
    var img = link.querySelector("img"), going = false;
    function go() {
      if (going) return;
      going = true;
      location.assign(link.href);
    }
    link.addEventListener("click", function (e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      e.preventDefault();
      going = false;
      link.classList.add("is-entering");
      img.addEventListener("transitionend", go, { once: true });
      setTimeout(go, GO_AFTER_MS);
    });
    window.addEventListener("pageshow", function () { link.classList.remove("is-entering"); });
  });

  window.LAB_PORTAL = true;
})();
