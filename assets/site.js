// Shared helpers: language toggle, number formatting, exchange rate, affiliate links.
(function () {
  var root = document.documentElement;
  var saved = null;
  try { saved = localStorage.getItem("lang"); } catch (e) {}
  var lang = saved || ((navigator.language || "zh").toLowerCase().indexOf("zh") === 0 ? "zh" : "en");
  root.setAttribute("data-lang", lang);

  document.addEventListener("DOMContentLoaded", function () {
    // Translucent header: show its edge only once content scrolls under it.
    var header = document.querySelector("header.site"), ticking = false;
    function edge() { ticking = false; if (header) header.classList.toggle("scrolled", window.scrollY > 4); }
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(edge); } }, { passive: true });
    edge();
    // Lets :active press feedback fire on touch-down in iOS Safari.
    document.addEventListener("touchstart", function () {}, { passive: true });
    var btn = document.querySelector(".lang-toggle");
    if (btn) {
      btn.addEventListener("click", function () {
        lang = lang === "zh" ? "en" : "zh";
        root.setAttribute("data-lang", lang);
        try { localStorage.setItem("lang", lang); } catch (e) {}
        document.dispatchEvent(new CustomEvent("langchange"));
      });
    }
    JP.wireAffiliateLinks(document);
  });
})();

window.JP = {
  lang: function () { return document.documentElement.getAttribute("data-lang") || "zh"; },
  t: function (zh, en) { return JP.lang() === "en" ? en : zh; },
  money: function (n) {
    if (!isFinite(n)) return "–";
    return "NT$ " + Math.round(n).toLocaleString("en-US");
  },
  yen: function (n) {
    if (!isFinite(n)) return "–";
    return "¥" + Math.round(n).toLocaleString("en-US");
  },
  val: function (id) {
    var el = document.getElementById(id);
    if (!el) return NaN;
    var v = parseFloat(String(el.value).replace(/,/g, ""));
    return isNaN(v) ? NaN : v;
  },
  bind: function (fn) {
    document.addEventListener("input", fn);
    document.addEventListener("change", fn);
    document.addEventListener("langchange", fn);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fn);
    else fn();
  },
  pad: function (n) { return (n < 10 ? "0" : "") + n; },
  isoDate: function (d) { return d.getFullYear() + "-" + JP.pad(d.getMonth() + 1) + "-" + JP.pad(d.getDate()); },
  addDays: function (iso, days) {
    var d = new Date(iso + "T00:00:00");
    d.setDate(d.getDate() + days);
    return JP.isoDate(d);
  },
  // Default dates: 30 days from now, for `nights` nights.
  defaultDates: function (startId, endId, nights) {
    var s = document.getElementById(startId), e = document.getElementById(endId);
    var start = JP.addDays(JP.isoDate(new Date()), 30);
    if (s && !s.value) s.value = start;
    if (e && !e.value) e.value = JP.addDays(s.value, nights || 5);
  },

  // ---- exchange rate (JPY -> TWD) ----
  // Live rate from open.er-api.com (free, no key), cached for 12 hours, with a built-in fallback.
  fx: { rate: window.JP_CONFIG ? JP_CONFIG.fallback_rate : 0.205, live: false, updated: "" },
  loadRate: function (cb) {
    try {
      var c = JSON.parse(localStorage.getItem("jpyTwd") || "null");
      if (c && Date.now() - c.at < 12 * 3600 * 1000) {
        JP.fx = { rate: c.rate, live: true, updated: c.updated };
        if (cb) cb();
        return;
      }
    } catch (e) {}
    fetch("https://open.er-api.com/v6/latest/JPY")
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (d && d.rates && d.rates.TWD) {
          JP.fx = { rate: d.rates.TWD, live: true, updated: (d.time_last_update_utc || "").slice(5, 16) };
          try { localStorage.setItem("jpyTwd", JSON.stringify({ rate: JP.fx.rate, updated: JP.fx.updated, at: Date.now() })); } catch (e) {}
        }
      })
      .catch(function () {})
      .then(function () { if (cb) cb(); });
  },

  // ---- affiliate links ----
  // JP_CONFIG.affiliates[merchant] is a template containing {url} (URL-encoded) or {raw} (as is),
  // e.g. a Travelpayouts / Involve Asia deep link. Empty template = plain link.
  aff: function (merchant, url) {
    var cfg = (window.JP_CONFIG && JP_CONFIG.affiliates) || {};
    var t = cfg[merchant];
    if (!t) return url;
    if (t.indexOf("{url}") >= 0) return t.replace("{url}", encodeURIComponent(url));
    if (t.indexOf("{raw}") >= 0) return t.replace("{raw}", url);
    // a bare "key=value" means: append it as a query parameter (Klook aid=, KKday cid=, Agoda cid=, Booking aid=)
    return url + (url.indexOf("?") >= 0 ? "&" : "?") + t;
  },
  // Any <a data-m="klook" data-u="https://..."> gets its href set through aff().
  wireAffiliateLinks: function (scope) {
    var links = (scope || document).querySelectorAll("a[data-m]");
    for (var i = 0; i < links.length; i++) {
      var a = links[i];
      a.href = JP.aff(a.getAttribute("data-m"), a.getAttribute("data-u"));
      a.target = "_blank";
      a.rel = "sponsored noopener";
    }
  },
  link: function (merchant, url, label, cls) {
    return '<a class="' + (cls || "btn") + '" target="_blank" rel="sponsored noopener" href="' +
      JP.aff(merchant, url).replace(/"/g, "&quot;") + '">' + label + "</a>";
  },
  search: {
    klook: function (q) { return "https://www.klook.com/zh-TW/search/result/?query=" + encodeURIComponent(q); },
    kkday: function (q) { return "https://www.kkday.com/zh-tw/product/productlist?keyword=" + encodeURIComponent(q); }
  }
};
