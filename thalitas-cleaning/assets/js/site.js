/* Thalita's Cleaning — site.js (v2.0.0). Vanilla, no dependencies.
   Progressive enhancement: every feature works (or degrades) without JS. */
(function () {
  "use strict";
  var doc = document.documentElement;
  doc.classList.remove("no-js");
  doc.classList.add("js");

  /* ---------- Mobile navigation ---------- */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  var desktop = window.matchMedia("(min-width: 1180px)");

  function setNav(open) {
    if (!toggle || !nav) return;
    toggle.setAttribute("aria-expanded", String(open));
    toggle.querySelector(".label").textContent = open ? "Close" : "Menu";
    nav.classList.toggle("is-open", open);
    document.body.classList.toggle("nav-open", open);
  }
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      setNav(toggle.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        setNav(false);
        toggle.focus();
      }
    });
    desktop.addEventListener ? desktop.addEventListener("change", function () { setNav(false); }) : null;
  }

  /* Sub-menus: buttons with aria-expanded (click/keyboard); hover handled in CSS on desktop */
  document.querySelectorAll(".nav-parent").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") === "true";
      document.querySelectorAll(".nav-parent[aria-expanded='true']").forEach(function (b) {
        if (b !== btn) b.setAttribute("aria-expanded", "false");
      });
      btn.setAttribute("aria-expanded", String(!open));
    });
  });
  document.addEventListener("click", function (e) {
    if (!desktop.matches) {
      if (nav && nav.classList.contains("is-open") && !e.target.closest(".site-header")) setNav(false);
      return;
    }
    if (!e.target.closest(".nav-list > li")) {
      document.querySelectorAll(".nav-parent[aria-expanded='true']").forEach(function (b) { b.setAttribute("aria-expanded", "false"); });
    }
  });

  /* ---------- Header shadow on scroll ---------- */
  var header = document.querySelector(".site-header");
  if (header) {
    var onScroll = function () { header.classList.toggle("is-scrolled", window.scrollY > 8); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* ---------- Reveal on scroll (skipped with reduced motion) ---------- */
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var reveals = document.querySelectorAll(".reveal");
  if (!reduce && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-visible"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("is-visible"); });
  }

  /* ---------- Carousels: arrows + counter (CSS hides them on desktop; swiping needs no JS) ---------- */
  document.querySelectorAll(".gallery, .ba-grid, .service-grid").forEach(function (row) {
    var items = row.children;
    var bar = document.createElement("div");
    bar.className = "carousel-nav";
    bar.innerHTML = '<button type="button" aria-label="Previous"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><span></span><button type="button" aria-label="Next"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button>';
    var prev = bar.firstChild, count = bar.children[1], next = bar.lastChild;
    function step() { return items.length > 1 ? items[1].offsetLeft - items[0].offsetLeft : row.clientWidth; }
    function update() {
      var end = row.scrollLeft + row.clientWidth >= row.scrollWidth - 2;
      var seen = Math.max(1, Math.floor((row.scrollLeft + row.clientWidth + 20) / step()));
      count.textContent = (end ? items.length : Math.min(seen, items.length)) + " / " + items.length;
      prev.disabled = row.scrollLeft < 2;
      next.disabled = end;
    }
    var target = 0, lastGo = 0;
    function go(dir) {
      // A tap during the slide counts from where the slide is heading, so quick taps are not lost.
      var from = Date.now() - lastGo < 1000 ? target : Math.round(row.scrollLeft / step());
      target = Math.max(0, Math.min(Math.round((row.scrollWidth - row.clientWidth) / step()), from + dir));
      lastGo = Date.now();
      row.scrollTo({ left: target * step(), behavior: reduce ? "auto" : "smooth" });
    }
    prev.addEventListener("click", function () { go(-1); });
    next.addEventListener("click", function () { go(1); });
    row.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    row.after(bar);
    update();
  });

  /* ---------- Video facade: loads YouTube (nocookie) only on click ---------- */
  document.querySelectorAll(".video-facade").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var id = btn.getAttribute("data-video");
      var iframe = document.createElement("iframe");
      iframe.className = "video-frame";
      iframe.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(id) + "?autoplay=1&rel=0";
      iframe.title = btn.getAttribute("data-title") || "Video";
      iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
      iframe.setAttribute("allowfullscreen", "");
      iframe.setAttribute("loading", "lazy");
      btn.replaceWith(iframe);
      iframe.focus();
    });
  });

  /* ---------- Quote forms (Formspree) ---------- */
  var MESSAGES = {
    name: "Please enter your name.",
    email: "Please enter a valid email address.",
    phone: "Please enter a phone number we can call (10 digits).",
    location: "Please tell us your city or ZIP code.",
    service: "Please choose a service."
  };

  function validate(form) {
    var ok = true;
    var first = null;
    form.querySelectorAll("[data-validate]").forEach(function (field) {
      var rule = field.getAttribute("data-validate");
      var v = (field.value || "").trim();
      var valid = true;
      if (rule === "name") valid = v.length >= 2;
      if (rule === "email") valid = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
      if (rule === "phone") valid = v.replace(/\D/g, "").replace(/^1(?=\d{10}$)/, "").length === 10;
      if (rule === "location") valid = v.length >= 2;
      if (rule === "service") valid = v !== "";
      var err = document.getElementById(field.id + "-error");
      field.setAttribute("aria-invalid", valid ? "false" : "true");
      if (err) err.textContent = valid ? "" : MESSAGES[rule];
      if (!valid) { ok = false; if (!first) first = field; }
    });
    if (first) first.focus();
    return ok;
  }

  document.querySelectorAll("form.quote-form").forEach(function (form) {
    var status = form.querySelector(".form-status");
    var button = form.querySelector("button[type='submit']");
    var started = Date.now();

    form.querySelectorAll("[data-validate]").forEach(function (f) {
      f.addEventListener("blur", function () {
        if (f.getAttribute("aria-invalid") === "true") validate(form);
      });
    });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      status.className = "form-status";
      status.textContent = "";
      if (!validate(form)) return;
      // Honeypot filled or submitted in under 3 s: almost certainly a bot.
      var hp = form.querySelector("input[name='_gotcha']");
      if ((hp && hp.value) || Date.now() - started < 3000) {
        status.className = "form-status is-success";
        status.textContent = "Thank you! Your request was received.";
        form.reset();
        return;
      }
      var original = button.innerHTML;
      button.disabled = true;
      button.textContent = "Sending…";
      fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { Accept: "application/json" }
      }).then(function (res) {
        if (!res.ok) throw new Error("HTTP " + res.status);
        status.className = "form-status is-success";
        status.textContent = "Thank you! We received your request and will reply within one business day. For anything urgent, call (774) 581-8037.";
        form.reset();
        if (typeof window.gtag === "function") window.gtag("event", "generate_lead", { form_id: form.id });
      }).catch(function () {
        status.className = "form-status is-error";
        status.innerHTML = "Sorry, something went wrong sending your request. Please call <a href=\"tel:+17745818037\">(774) 581-8037</a> or email <a href=\"mailto:cleaningthalitas@gmail.com\">cleaningthalitas@gmail.com</a>.";
      }).finally(function () {
        button.disabled = false;
        button.innerHTML = original;
        status.setAttribute("tabindex", "-1");
        status.focus();
      });
    });
  });
  /* ---------- GA4 contact-intent events (calls, WhatsApp, email, directions, reviews) ---------- */
  function track(name, params) {
    if (typeof window.gtag === "function") window.gtag("event", name, params);
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    var href = a.getAttribute("href") || "";
    var where = a.closest(".mobile-cta") ? "mobile_bar" : a.closest("header") ? "header" : a.closest("footer") ? "footer" : "content";
    var p = { link_location: where, page_path: location.pathname };
    if (href.indexOf("tel:") === 0) track("click_to_call", p);
    else if (href.indexOf("https://wa.me/") === 0) track("whatsapp_click", p);
    else if (href.indexOf("mailto:") === 0) track("email_click", p);
    else if (/google\.com\/maps|maps\.google|maps\.app\.goo\.gl/.test(href) && /query=229|Hudson/i.test(href)) track("directions_click", p);
    else if (/search\.google\.com\/local\/(?:reviews|writereview)|google\.com\/maps|thumbtack\.com|facebook\.com\/.*reviews|g\.page/.test(href) && a.closest("#reviews, .review-links, .review-cta")) track("review_link_click", Object.assign({ review_site: a.hostname }, p));
  });
})();
