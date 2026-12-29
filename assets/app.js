/* When Lambo Vova — bản cải tổ: nền sáng/tối, tiến độ đọc, làm mới giá, lọc tin. */
(function () {
  "use strict";

  /* ---------- nền sáng / tối ---------- */
  var root = document.documentElement;
  var btn = document.getElementById("theme");
  function syncBtn() {
    var dark = root.dataset.theme === "dark";
    if (btn) btn.setAttribute("aria-pressed", dark ? "true" : "false");
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", dark ? "#131110" : "#F7F2E8");
  }
  if (btn) {
    btn.addEventListener("click", function () {
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      try { localStorage.setItem("wlv-theme", root.dataset.theme); } catch (e) {}
      syncBtn();
    });
  }
  syncBtn();

  /* ---------- thanh tiến độ đọc ---------- */
  var bar = document.getElementById("progress");
  function onScroll() {
    if (!bar) return;
    var h = document.documentElement;
    var max = h.scrollHeight - h.clientHeight;
    bar.style.width = max > 0 ? ((h.scrollTop / max) * 100).toFixed(2) + "%" : "0%";
  }
  if (bar) {
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    onScroll();
  }

  /* ---------- dải giá: nhân đôi để chạy liền mạch trên điện thoại ---------- */
  var move = document.querySelector(".ticker-move");
  var track = document.querySelector(".ticker-track");
  var narrow = window.matchMedia && window.matchMedia("(max-width: 820px)").matches;
  var overflows = track ? track.scrollWidth > track.clientWidth + 4 : false;
  if (move && narrow && overflows && move.children.length && !move.dataset.cloned) {
    move.innerHTML = move.innerHTML + move.innerHTML;
    move.dataset.cloned = "1";
  }

  /* ---------- làm mới giá: cùng nguồn CoinGecko mà web hiện tại dùng ---------- */
  var IDS = ["bitcoin", "ethereum", "binancecoin", "solana"];
  var LABEL = { bitcoin: "BTC", ethereum: "ETH", binancecoin: "BNB", solana: "SOL" };
  function fmtUsd(v) {
    if (v >= 1000) return "$" + Math.round(v).toLocaleString("de-DE");
    if (v >= 1) return "$" + v.toFixed(2).replace(".", ",");
    return "$" + v.toFixed(4).replace(".", ",");
  }
  function fmtPct(v) {
    var s = v > 0 ? "+" : "";
    return s + v.toFixed(2).replace(".", ",") + "%";
  }
  function paint(data) {
    IDS.forEach(function (id) {
      var row = data[id];
      if (!row) return;
      var cells = document.querySelectorAll('[data-px="' + id + '"]');
      for (var i = 0; i < cells.length; i++) cells[i].textContent = fmtUsd(row.usd);
      var chgs = document.querySelectorAll('[data-pc="' + id + '"]');
      for (var j = 0; j < chgs.length; j++) {
        var c = row.usd_24h_change;
        chgs[j].textContent = fmtPct(c);
        chgs[j].className = "chg " + (c > 0 ? "up" : c < 0 ? "down" : "");
      }
      var tks = document.querySelectorAll('[data-tk="' + LABEL[id] + '"]');
      for (var k = 0; k < tks.length; k++) tks[k].textContent = fmtUsd(row.usd);
    });
    var tstamp = document.getElementById("ticker-stamp");
    if (tstamp) tstamp.textContent = new Date().toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" });
    var stamp = document.getElementById("px-stamp");
    if (stamp) {
      var d = new Date();
      stamp.textContent = d.toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" });
    }
  }
  function refresh() {
    var url = "https://api.coingecko.com/api/v3/simple/price?ids=" + IDS.join(",") +
      "&vs_currencies=usd&include_24hr_change=true";
    fetch(url, { cache: "no-store" })
      .then(function (r) { return r.json(); })
      .then(paint)
      .catch(function () { /* giữ nguyên số đã ghi lúc dựng trang */ });
  }
  if (document.querySelector("[data-px]") || document.querySelector("[data-tk]")) {
    refresh();
    setInterval(refresh, 120000);
  }

  /* ---------- lọc tin ---------- */
  var chips = document.querySelectorAll(".chip[data-filter]");
  var rows = document.querySelectorAll("[data-cat]");
  if (chips.length && rows.length) {
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var want = chip.dataset.filter;
        chips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
        rows.forEach(function (r) {
          r.hidden = !(want === "all" || r.dataset.cat === want);
        });
      });
    });
  }
})();
