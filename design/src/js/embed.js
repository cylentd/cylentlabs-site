/* The embed (a ::embed with a poster under it): the poster is a link to the live page. A plain tap swaps it for that
   page in a frame, so nothing heavy downloads until the reader asks. A click meant for a new tab (Cmd, Ctrl, Shift,
   Alt, middle button) is left to the browser, and without scripts the link opens the page in a new tab. */
(function () {
  "use strict";

  document.querySelectorAll("[data-embed]").forEach(function (fig) {
    var link = fig.querySelector(".embed__start");
    link.addEventListener("click", function (e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      var frame = document.createElement("iframe");
      frame.className = "embed__frame";
      frame.src = link.href;
      frame.title = link.querySelector(".embed__label").textContent;
      frame.setAttribute("allow", "fullscreen; xr-spatial-tracking");
      frame.setAttribute("allowfullscreen", "");
      link.replaceWith(frame);
      fig.classList.add("is-live");
    });
  });

  window.LAB_EMBED = true;
})();
