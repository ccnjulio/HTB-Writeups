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
