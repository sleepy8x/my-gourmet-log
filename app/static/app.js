// マイグルメ帳 フロントエンド（フレームワークなしの素のJS）
"use strict";

const $ = (sel) => document.querySelector(sel);

const escapeHtml = (s) =>
  String(s ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])
  );

const starsHtml = (n) =>
  `<span class="stars-view" aria-label="評価${n}">${"★".repeat(n)}<span class="off">${"★".repeat(5 - n)}</span></span>`;

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (res.status === 204) return null;
  const data = await res.json();
  if (!res.ok) {
    const err = new Error(data.error || "エラーが発生しました");
    err.fields = data.fields;
    throw err;
  }
  return data;
}

// ------------------------------------------------------------ タブ切り替え
document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((t) => {
      t.classList.toggle("is-active", t === tab);
      t.setAttribute("aria-selected", t === tab);
    });
    document.querySelectorAll(".view").forEach((v) =>
      v.classList.toggle("is-active", v.id === tab.dataset.view)
    );
    if (tab.dataset.view === "view-log") loadList();
  });
});

// ------------------------------------------------------------ お店ログ一覧
let cache = [];

async function loadList() {
  const params = new URLSearchParams({
    q: $("#search-q").value.trim(),
    genre: $("#search-genre").value,
  });
  cache = await api(`/api/restaurants?${params}`);
  const list = $("#restaurant-list");
  list.innerHTML = cache
    .map(
      (r) => `
    <li class="card" data-id="${r.id}" tabindex="0">
      <div class="card-top"><h3>${escapeHtml(r.name)}</h3>${starsHtml(r.rating)}</div>
      <div class="meta">
        ${r.genre ? `<span class="tag">${escapeHtml(r.genre)}</span>` : ""}
        ${r.area ? `<span>📍${escapeHtml(r.area)}</span>` : ""}
        ${r.visited_on ? `<span>${escapeHtml(r.visited_on)}</span>` : ""}
      </div>
      ${r.memo ? `<p class="memo">${escapeHtml(r.memo)}</p>` : ""}
    </li>`
    )
    .join("");
  $("#empty-msg").hidden = cache.length > 0 || params.get("q") || params.get("genre");
}

async function loadGenres() {
  const genres = await api("/api/genres");
  const select = $("#search-genre");
  const current = select.value;
  select.innerHTML =
    `<option value="">すべて</option>` +
    genres.map((g) => `<option>${escapeHtml(g)}</option>`).join("");
  select.value = genres.includes(current) ? current : "";
  $("#genre-options").innerHTML = genres.map((g) => `<option value="${escapeHtml(g)}">`).join("");
}

let searchTimer;
$("#search-q").addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadList, 250);
});
$("#search-genre").addEventListener("change", loadList);

$("#restaurant-list").addEventListener("click", (e) => {
  const card = e.target.closest(".card");
  if (card) openEditor(cache.find((r) => r.id === Number(card.dataset.id)));
});
$("#restaurant-list").addEventListener("keydown", (e) => {
  if (e.key === "Enter") e.target.closest(".card")?.click();
});

// ------------------------------------------------------------ 登録・編集
const dialog = $("#edit-dialog");
const form = $("#edit-form");

function openEditor(r = null) {
  form.reset();
  $("#form-error").hidden = true;
  $("#edit-title").textContent = r ? "お店を編集" : "お店を登録";
  $("#btn-delete").hidden = !r;
  form.elements.id.value = r?.id ?? "";
  if (r) {
    for (const key of ["name", "genre", "area", "visited_on", "memo"]) {
      form.elements[key].value = r[key] ?? "";
    }
    form.querySelector(`input[name=rating][value="${r.rating}"]`).checked = true;
  } else {
    form.elements.visited_on.value = new Date().toLocaleDateString("sv-SE"); // YYYY-MM-DD
  }
  dialog.showModal();
  if (!r) form.elements.name.focus();
}

$("#fab-add").addEventListener("click", () => openEditor());
$("#btn-cancel").addEventListener("click", () => dialog.close());

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(form);
  const id = fd.get("id");
  const body = Object.fromEntries(fd);
  delete body.id;
  try {
    await api(id ? `/api/restaurants/${id}` : "/api/restaurants", {
      method: id ? "PUT" : "POST",
      body: JSON.stringify(body),
    });
    dialog.close();
    await Promise.all([loadGenres(), loadList()]);
  } catch (err) {
    const msg = err.fields ? Object.values(err.fields).join(" / ") : err.message;
    $("#form-error").textContent = msg;
    $("#form-error").hidden = false;
  }
});

$("#btn-delete").addEventListener("click", async () => {
  const id = form.elements.id.value;
  if (!id || !confirm("このお店を削除しますか？")) return;
  await api(`/api/restaurants/${id}`, { method: "DELETE" });
  dialog.close();
  await Promise.all([loadGenres(), loadList()]);
});

// ------------------------------------------------------------ AIピックアップ
$("#pick-chips").addEventListener("click", (e) => {
  if (e.target.classList.contains("chip")) $("#pick-query").value = e.target.textContent;
});

$("#pick-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = e.submitter;
  const out = $("#pick-result");
  btn.disabled = true;
  btn.textContent = "考え中…";
  try {
    const res = await api("/api/recommend", {
      method: "POST",
      body: JSON.stringify({ query: $("#pick-query").value }),
    });
    const note =
      res.source === "ai" ? "AIが過去のログから選びました"
      : res.source === "keyword" ? "キーワード検索で選びました（APIキー未設定時のモード）"
      : "";
    out.innerHTML =
      (res.message ? `<p class="source-note">${escapeHtml(res.message)}</p>` : "") +
      res.picks
        .map(
          (p) => `<article class="pick-card"><h3>${escapeHtml(p.name)}</h3><p>${escapeHtml(p.reason)}</p></article>`
        )
        .join("") +
      (res.picks.length && !res.message ? `<p class="source-note">${note}</p>` : "");
  } catch (err) {
    out.innerHTML = `<p class="source-note">${escapeHtml(err.message)}</p>`;
  } finally {
    btn.disabled = false;
    btn.textContent = "お店を選んでもらう";
  }
});

// ------------------------------------------------------------ 初期化
loadGenres();
loadList();
