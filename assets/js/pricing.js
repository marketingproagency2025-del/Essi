/* The price panels on the services page. Prices come from data-cost, words from the
   panel's own data- attributes: this file holds no copy and no price. */
(function () {
  "use strict";
  var stage = document.querySelector("[data-price-stage]");
  if (!stage) return;
  var panels = Array.prototype.slice.call(stage.querySelectorAll(".price-panel"));
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var d = stage.dataset;

  function money(n) {
    return d.money.replace("{n}", String(n).replace(/\B(?=(\d{3})+$)/g, d.sep));
  }

  function count(el, to) {
    cancelAnimationFrame(el._raf);
    var from = el._n || 0;
    if (still || from === to) { el._n = to; el.textContent = money(to); return; }
    var t0 = 0;
    var tick = function (t) {
      if (!t0) t0 = t;
      var k = Math.min(1, (t - t0) / 600);
      k = 1 - Math.pow(1 - k, 3);
      el._n = Math.round(from + (to - from) * k);
      el.textContent = money(el._n);
      if (k < 1) el._raf = requestAnimationFrame(tick);
    };
    el._raf = requestAnimationFrame(tick);
  }

  function refresh(p, fast) {
    var b = p.querySelector(".price-panel__price b");
    var unit = p.querySelector("[data-unit]");
    var range = p.querySelector("input[type=range]");
    var ask = p.querySelector(".price-panel__ask");
    var what = p.querySelector(".price-panel__name").textContent;
    var to = +p.dataset.cost;
    if (range) {
      to *= +range.value;
      var label = p.dataset.count.replace("{n}", range.value);
      p.querySelector("output").textContent = label;
      unit.textContent = p.dataset.times.replace("{n}", range.value);
      range.style.setProperty("--at", ((range.value - range.min) / (range.max - range.min) * 100) + "%");
      what += ", " + label;
    }
    if (fast) { b._n = to; b.textContent = money(to); } else count(b, to);
    ask.href = ask.href.split("?")[0] + "?text=" + encodeURIComponent(d.hi.replace("{x}", what));
  }

  function open(p, focus) {
    panels.forEach(function (x) {
      var on = x === p;
      if (on && !x.classList.contains("is-open")) x.querySelector(".price-panel__price b")._n = 0;
      x.classList.toggle("is-open", on);
      x.querySelector(".price-panel__head").setAttribute("aria-expanded", on ? "true" : "false");
    });
    refresh(p);
    if (focus) p.querySelector(".price-panel__ask").focus({ preventScroll: true });
  }

  stage.classList.add("price-stage--live");
  panels.forEach(function (p) {
    var head = p.querySelector(".price-panel__head");
    head.addEventListener("click", function (e) { open(p, e.detail === 0); });
    var range = p.querySelector("input[type=range]");
    if (range) range.addEventListener("input", function () { refresh(p, true); });
    refresh(p, true);
  });

  /* the first panel opens when the section comes into view, so its price counts up in front of the reader */
  var first = panels[0];
  first.classList.add("is-open");
  first.querySelector(".price-panel__head").setAttribute("aria-expanded", "true");
  if ("IntersectionObserver" in window && !still) {
    var seen = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return;
      seen.disconnect();
      if (first.classList.contains("is-open")) { first.querySelector(".price-panel__price b")._n = 0; refresh(first); }
    }, { threshold: 0.35 });
    seen.observe(stage);
  }
})();
