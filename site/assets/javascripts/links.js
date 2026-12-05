// Open in a new tab: every card/link on the home page, and every external link site-wide.
// The navigation menus (sidebar, table of contents, header search) keep normal behaviour.
(function () {
  function newTab(a) {
    a.setAttribute("target", "_blank");
    a.setAttribute("rel", "noopener");
  }
  function init() {
    var isHome = !!document.querySelector(".difficulty-section");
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
