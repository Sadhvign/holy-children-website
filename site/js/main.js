(function () {
  const API = window.SITE_CONFIG.API_URL;
  let lang = localStorage.getItem("lang") || "en";
  const t = (k) => (window.LANG[lang] && window.LANG[lang][k]) || window.LANG.en[k] || k;
  const $ = (id) => document.getElementById(id);

  // ---------- Language switch ----------
  function applyLang() {
    document.documentElement.lang = lang;
    document.querySelectorAll("[data-i18n]").forEach((el) => { const k = el.dataset.i18n; if (window.LANG[lang][k] || window.LANG.en[k]) el.textContent = t(k); });
    document.querySelectorAll("[data-i18n-ph]").forEach((el) => { el.placeholder = t(el.dataset.i18nPh); });
    $("langBtn").textContent = lang === "en" ? "ಕನ್ನಡ" : "English";
    renderClassButtons();
    loadLists();
  }
  $("langBtn").addEventListener("click", () => {
    lang = lang === "en" ? "kn" : "en";
    localStorage.setItem("lang", lang);
    applyLang();
  });

  // ---------- Notices and calendar (from data/*.json) ----------
  function li(title, date) {
    const item = document.createElement("li");
    const d = document.createElement("span"); d.className = "date"; d.textContent = date;
    const b = document.createElement("strong"); b.textContent = title;
    item.append(d, b);
    return item;
  }
  async function fill(url, listId) {
    try {
      const rows = await (await fetch(url, { cache: "no-cache" })).json();
      const ul = $(listId); ul.innerHTML = "";
      rows.forEach((r) => ul.append(li(lang === "kn" && r.title_kn ? r.title_kn : r.title, r.date)));
      if (listId === "noticeList" && rows[0]) $("newsText").textContent = (lang === "kn" && rows[0].title_kn ? rows[0].title_kn : rows[0].title);
    } catch (e) { console.error(e); }
  }
  function loadLists() { fill("data/notices.json", "noticeList"); fill("data/calendar.json", "calendarList"); }

  // ---------- Question paper search ----------
  function renderClassButtons() {
    const box = $("classButtons"); box.innerHTML = "";
    for (let c = 1; c <= 10; c++) {
      const b = document.createElement("button");
      b.type = "button"; b.className = "btn"; b.textContent = t("classLabel") + " " + c;
      b.addEventListener("click", () => { $("q").value = String(c); search(String(c)); });
      box.append(b);
    }
  }
  async function search(q) {
    $("searchStatus").textContent = t("searching");
    $("results").innerHTML = "";
    try {
      const res = await fetch(API + "/search?q=" + encodeURIComponent(q));
      const data = await res.json();
      const items = data.results || [];
      $("searchStatus").textContent = items.length ? items.length + " " + t("found") : t("noResults");
      items.forEach((p) => {
        const item = document.createElement("li");
        const a = document.createElement("a");
        a.href = "/" + p.s3Key; a.target = "_blank"; a.rel = "noopener";
        a.textContent = t("classLabel") + " " + p.cls + " · " + p.subject + " · " + p.year + " · " + p.exam +
          " · " + (p.kind === "answers" ? t("answers") : t("question"));
        item.append(a); $("results").append(item);
      });
    } catch (e) { console.error(e); $("searchStatus").textContent = t("error"); }
  }
  $("searchForm").addEventListener("submit", (e) => { e.preventDefault(); const q = $("q").value.trim(); if (q) search(q); });

  // ---------- Admissions enquiry ----------
  $("enquiryForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const body = { name: $("eName").value, phone: $("ePhone").value, cls: $("eClass").value,
                   message: $("eMsg").value, website: $("eWebsite").value };
    $("enquiryStatus").textContent = t("sending");
    try {
      const res = await fetch(API + "/enquiry", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      if (!res.ok) throw new Error(res.status);
      $("enquiryStatus").textContent = t("thanks");
      e.target.reset();
    } catch (err) { console.error(err); $("enquiryStatus").textContent = t("error"); }
  });

  $("year").textContent = new Date().getFullYear();
  applyLang();
})();
