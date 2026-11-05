/* Grocery Build Playbook: site-wide 3D interactions (no dependencies).
   - tilt for cards
   - mouse parallax for the hero and page banners
   - 3D scroll-reveal for page sections */
(function () {
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = window.matchMedia && window.matchMedia("(pointer: fine)").matches;
  var observer = null;

  function tilt(el, max, base) {
    if (el.dataset.gpTilt) return;
    el.dataset.gpTilt = "1";
    el.addEventListener("mousemove", function (e) {
      var r = el.getBoundingClientRect();
      var x = (e.clientX - r.left) / r.width - 0.5;
      var y = (e.clientY - r.top) / r.height - 0.5;
      el.style.transform = "perspective(900px) rotateX(" + (-y * max).toFixed(2) + "deg) rotateY(" +
        (x * max).toFixed(2) + "deg) " + (base || "translateZ(6px)");
    });
    el.addEventListener("mouseleave", function () { el.style.transform = ""; });
  }

  function reveal() {
    var targets = document.querySelectorAll(
      ".md-typeset > h2, .md-typeset > .admonition, .md-typeset > details, .md-typeset > table, " +
      ".md-typeset > .tabbed-set, .md-typeset > .highlight, .md-typeset > .gp-say, " +
      ".md-typeset > .gp-stack, .md-typeset > .grid, .md-typeset > .md-typeset__scrollwrap, " +
      ".md-typeset > .gp-day, .md-typeset > .gp-timeline"
    );
    if (!("IntersectionObserver" in window)) return;
    if (observer) observer.disconnect();
    observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("gp-in"); observer.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.05 });
    targets.forEach(function (el) {
      // anything already on screen shows immediately
      var r = el.getBoundingClientRect();
      el.classList.add("gp-reveal");
      if (r.top < window.innerHeight) el.classList.add("gp-in");
      else observer.observe(el);
    });
  }

  function init() {
    if (reduce) return;
    document.documentElement.classList.add("gp-js");
    reveal();
    if (!fine) return; // no hover effects on touch screens
    document.querySelectorAll(".md-typeset .grid.cards > ul > li").forEach(function (el) { tilt(el, 8); });
    document.querySelectorAll(".gp-banner, .gp-hero").forEach(function (el) { tilt(el, 4, ""); });
  }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(init);   // Material instant navigation
  } else {
    document.addEventListener("DOMContentLoaded", init);
  }
})();
