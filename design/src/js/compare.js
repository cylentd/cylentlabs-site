/* The drag compare (::compare in a lab note): two pictures stacked, the after one clipped to start at --pos.
   Pressing anywhere on the frame moves the split there and dragging follows the finger; the frame keeps vertical
   swipes for scrolling (touch-action: pan-y in lab.css). The range input, hidden until now, is the keyboard way:
   arrow keys move the split. Without scripts the split stays halfway. */
(function () {
  "use strict";
  const FULL = 100; // the split as a percentage of the frame's width

  /* Where along the frame a pointer at clientX sits, as a percentage, clamped to the frame. */
  function pos(clientX, left, width) {
    return Math.min(Math.max(((clientX - left) / width) * FULL, 0), FULL);
  }

  document.querySelectorAll("[data-compare]").forEach(function (fig) {
    var frame = fig.querySelector(".compare__frame"), range = frame.querySelector(".compare__range"), held = false;
    function set(p) {
      frame.style.setProperty("--pos", p + "%");
      range.value = String(p);
    }
    function follow(e) {
      var r = frame.getBoundingClientRect();
      set(Math.round(pos(e.clientX, r.left, r.width)));
    }
    frame.addEventListener("pointerdown", function (e) {
      held = true;
      frame.setPointerCapture(e.pointerId);
      follow(e);
    });
    frame.addEventListener("pointermove", function (e) { if (held) follow(e); });
    frame.addEventListener("pointerup", function () { held = false; });
    frame.addEventListener("pointercancel", function () { held = false; });
    range.addEventListener("input", function () { set(+range.value); });
    range.hidden = false;
  });

  window.LAB_COMPARE = { pos: pos };
})();
