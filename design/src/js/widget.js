/* Shared wiring for the lab note's widgets. lab.py renders each widget's controls hidden beside a fallback picture;
   LAB_WIDGET(name, render, setup) finds every figure marked data-widget="<name>", redraws on any slider, writes each
   slider's value wherever data-out names it, then swaps the controls in for the picture and its caption (the widget's
   hint replaces the caption). Without scripts the reader keeps the picture and caption. */
(function () {
  "use strict";

  /* A slider's value written to as many decimals as its step has: step 1 gives "4", step 0.01 gives "0.30". */
  function label(value, step) {
    var decimals = (String(step).split(".")[1] || "").length;
    return Number(value).toFixed(decimals);
  }

  /* format(key, value), optional: the text a slider's value shows as (the day widget's clock); default label(). */
  function widget(name, render, setup, format) {
    document.querySelectorAll('[data-widget="' + name + '"]').forEach(function (fig) {
      var box = fig.querySelector(".widget"), g = box.querySelector(".widget__g"), inputs = box.querySelectorAll("[data-in]");
      function show(key, text) {
        box.querySelectorAll('[data-out="' + key + '"]').forEach(function (el) { el.textContent = text; });
      }
      function redraw() {
        var values = {};
        inputs.forEach(function (input) {
          var key = input.getAttribute("data-in");
          values[key] = +input.value;
          show(key, format ? format(key, values[key]) : label(input.value, input.getAttribute("step")));
        });
        g.innerHTML = render(values, box);
      }
      inputs.forEach(function (input) { input.addEventListener("input", redraw); });
      if (setup) setup(box, redraw, show);
      redraw();
      fig.querySelector("img").hidden = true;
      var cap = fig.querySelector("figcaption");
      if (cap) cap.hidden = true;
      box.hidden = false;
    });
  }

  widget.label = label;
  window.LAB_WIDGET = widget;
})();
