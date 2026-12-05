// Home page filters: text search + difficulty + OS + OSCP-like.
(function () {
  function init() {
    var grid = document.querySelector(".machine-grid");
    if (!grid) return;
    var state = { difficulty: "all", os: "all" };
    var search = document.getElementById("machine-search");
    var oscp = document.getElementById("oscp-only");
    var empty = document.getElementById("no-results");

    function apply() {
      var q = (search.value || "").trim().toLowerCase();
      var shown = 0;
      grid.querySelectorAll(".machine-card").forEach(function (card) {
        var ok =
          (state.difficulty === "all" || card.dataset.difficulty === state.difficulty) &&
          (state.os === "all" || card.dataset.os === state.os) &&
          (!oscp.checked || card.dataset.oscp === "true") &&
          (!q || card.dataset.search.indexOf(q) !== -1);
        card.hidden = !ok;
        if (ok) shown++;
      });
      empty.hidden = shown !== 0;
    }

    document.querySelectorAll(".filter-btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.dataset.filter;
        state[key] = btn.dataset.value;
        document.querySelectorAll('.filter-btn[data-filter="' + key + '"]').forEach(function (b) {
          b.classList.toggle("active", b === btn);
        });
        apply();
      });
    });
    search.addEventListener("input", apply);
    oscp.addEventListener("change", apply);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();

// Open in a new tab: every card/link on the home page, and every external link site-wide.
// The navigation menus (sidebar, table of contents, header search) keep normal behaviour.
(function () {
  function newTab(a) {
    a.setAttribute("target", "_blank");
    a.setAttribute("rel", "noopener");
  }
  function init() {
    var isHome = !!document.querySelector(".machine-grid");
    document.querySelectorAll("a[href]").forEach(function (a) {
      var href = a.getAttribute("href");
      if (!href || href.charAt(0) === "#" || a.closest(".md-nav, .md-search, .md-header__title")) return;
      var external = a.host && a.host !== window.location.host;
      var homeContent = isHome && a.closest(".md-content");
      if (external || homeContent) newTab(a);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
