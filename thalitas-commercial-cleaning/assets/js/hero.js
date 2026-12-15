/* Home hero: cross-fades the photos. Without JS, or with reduced motion, the first photo stays. */
(function () {
  "use strict";
  var slides = document.querySelectorAll(".slide");
  var bar = document.querySelector(".hero-dots");
  if (slides.length < 2 || !bar || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var now = 0, timer = null;

  function show(n) {
    slides[now].classList.remove("is-on");
    dots[now].removeAttribute("aria-current");
    now = n;
    slides[now].classList.add("is-on");
    dots[now].setAttribute("aria-current", "true");
  }
  function play(on) {
    clearInterval(timer);
    timer = on ? setInterval(function () { if (!document.hidden) show((now + 1) % slides.length); }, 6000) : null;
    pause.setAttribute("aria-label", on ? "Pause photos" : "Play photos");
    pause.classList.toggle("is-paused", !on);
  }
  var dots = Array.prototype.map.call(slides, function (_, n) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "dot";
    b.setAttribute("aria-label", "Photo " + (n + 1) + " of " + slides.length);
    b.addEventListener("click", function () { show(n); play(false); });
    bar.appendChild(b);
    return b;
  });
  var pause = document.createElement("button");
  pause.type = "button";
  pause.className = "pause";
  pause.addEventListener("click", function () { play(!timer); });
  bar.appendChild(pause);
  bar.hidden = false;
  dots[0].setAttribute("aria-current", "true");
  play(true);
})();
