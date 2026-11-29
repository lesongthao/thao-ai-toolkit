"""Tài sản HTML/CSS/JS sạch chuẩn `showcase-concierge` cho mẫu khởi tạo `concierge-demo`."""

from __future__ import annotations

EXTRA_CSS = """
.demo-hero-title { margin: 0 0 10px; font-size: clamp(1.8rem, 3.2vw, 2.7rem); font-weight: 800; line-height: 1.15; }
.demo-hero-sub { margin: 0; max-width: 620px; font-size: 15px; color: rgba(244, 249, 251, 0.92); }
.demo-cell-main { flex: 1; min-width: 0; }
.demo-cell-main label { display: block; font-size: 12px; font-weight: 700; color: var(--fg-soft); margin-bottom: 2px; }
.demo-cell-main input, .demo-cell-main select {
  width: 100%; border: none; background: transparent; color: var(--fg); font-family: inherit; font-size: 14px; font-weight: 700;
}
.demo-composer {
  border: 2px solid #89a8ba; border-radius: 16px; background: var(--surface); padding: 12px 15px;
}
.demo-composer textarea {
  width: 100%; min-height: 56px; border: none; background: transparent; font-family: inherit; font-size: 14px; color: var(--fg); resize: vertical;
}
.demo-composer-foot {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  padding-top: 10px; margin-top: 8px; border-top: 1px solid #bfd2dd;
}
.demo-presets { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 8px; margin-top: 12px; }
.demo-banner {
  padding: 12px 15px; border-radius: 12px; border: 1px solid var(--ok-border);
  background: var(--ok-bg); color: var(--ok); font-weight: 700; margin-bottom: 14px;
}
.demo-banner.is-err { border-color: var(--crit-border); background: var(--crit-bg); color: var(--crit); }
.demo-steps { display: grid; gap: 12px; }
.demo-step {
  padding: 14px 16px; border-radius: 14px; border: 1.5px solid var(--border);
  border-left: 4px solid var(--primary); background: var(--surface);
}
.demo-voucher-body { padding: 18px 22px; }
.demo-receipt-row { display: flex; justify-content: space-between; gap: 12px; padding: 6px 0; border-bottom: 1px dashed var(--border); }
.demo-receipt-row:last-child { border-bottom: none; }
.demo-catalog { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 16px; }
"""

APP_JS = '''function parseSmartBudget(raw) {
  const s = String(raw ?? "").trim().toLowerCase();
  if (!s) return 0;
  const mHalf = s.match(/^(\\d+)\\s*(?:tr|triệu|trieu)\\s*rưỡi$/);
  if (mHalf) return Number(mHalf[1]) * 1000000 + 500000;
  const mTr = s.match(/^(\\d+(?:[.,]\\d+)?)\\s*(?:tr|triệu|trieu|t)$/);
  if (mTr) return Math.round(Number(mTr[1].replace(",", ".")) * 1000000);
  const digits = s.replace(/[^\\d]/g, "");
  return digits ? Number(digits) : 0;
}

function fmtVnd(n) {
  return Number(n || 0).toLocaleString("vi-VN") + "đ";
}

function humanizeText(raw) {
  return String(raw ?? "").replace(/\\s*\\u00b7\\s*/g, ", ").trim();
}

const formEl = document.getElementById("planForm");
const queryEl = document.getElementById("queryInput");
const budgetEl = document.getElementById("budgetInput");
const modeEl = document.getElementById("modeSelect");
const submitBtn = document.getElementById("submitBtn");
const statusPill = document.getElementById("statusPill");
const statusText = document.getElementById("statusText");
const timelineRoot = document.getElementById("timelineRoot");
const costRoot = document.getElementById("costRoot");
const traceRoot = document.getElementById("traceRoot");
let lastOutputText = "";

function switchTab(name) {
  document.querySelectorAll(".ui-tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === name));
  document.getElementById("panelExplore").classList.toggle("ui-hidden", name !== "explore");
  document.getElementById("panelResult").classList.toggle("ui-hidden", name !== "result");
}

function renderLoading() {
  switchTab("result");
  timelineRoot.innerHTML = '<div class="ui-skel-row"></div><div class="ui-skel-row"></div>';
}

function renderResult(data) {
  const steps = data.steps || [];
  lastOutputText = steps.map((s) => `${s.slot}: ${s.title} (${s.note})`).join("\\n");
  timelineRoot.innerHTML = `
    <div class="demo-banner">${humanizeText(data.summary)}</div>
    <div class="demo-steps">${steps.map((s, idx) => `
      <article class="demo-step">
        <div class="ui-num" style="font-weight:800;color:var(--primary)">${idx + 1}. ${s.slot}</div>
        <h4 style="margin:4px 0">${humanizeText(s.title)}</h4>
        <p style="margin:0;color:var(--fg-muted)">${humanizeText(s.note)}</p>
      </article>`).join("")}
    </div>`;
  const c = data.cost || {};
  costRoot.innerHTML = `
    <div class="ui-voucher-head">
      <div><div style="font-size:12px;color:var(--gold-light)">Tổng dự kiến</div><div class="ui-voucher-total ui-num">${fmtVnd(c.total_vnd)}</div></div>
      <span class="ui-status">${humanizeText(c.mode || "Tiêu chuẩn")}</span>
    </div>
    <div class="demo-voucher-body">
      <div class="demo-receipt-row"><span>Chi phí cơ bản</span><strong class="ui-num">${fmtVnd(c.base_vnd)}</strong></div>
      <div class="demo-receipt-row"><span>Dự phòng</span><strong class="ui-num">${fmtVnd(c.buffer_vnd)}</strong></div>
    </div>`;
  const t = data.trace || {};
  traceRoot.textContent = `Nguồn: ${t.model || "n/a"}, gọi công cụ ${t.tool_calls || 0} lần, độ trễ ${t.elapsed_s || 0}s`;
}

async function runPlan() {
  const text = queryEl.value.trim() || "Tạo phương án triển khai mẫu cho nhóm 3 người trong 1 ngày.";
  const budgetVnd = parseSmartBudget(budgetEl.value) || 2000000;
  submitBtn.disabled = true;
  statusPill.className = "ui-status is-busy";
  statusText.textContent = "Đang xử lý…";
  renderLoading();
  try {
    const res = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, budget_vnd: budgetVnd, mode: modeEl.value })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Lỗi máy chủ");
    statusPill.className = "ui-status";
    statusText.textContent = "Sẵn sàng tư vấn";
    renderResult(data);
  } catch (err) {
    statusPill.className = "ui-status is-err";
    statusText.textContent = "Có lỗi xử lý";
    timelineRoot.innerHTML = `<div class="demo-banner is-err">${humanizeText(err.message)}</div><button type="button" class="ui-btn" id="retryBtn">Thử lại</button>`;
    document.getElementById("retryBtn").addEventListener("click", runPlan);
  } finally {
    submitBtn.disabled = false;
  }
}

document.querySelectorAll(".ui-tab-btn").forEach((b) => b.addEventListener("click", () => switchTab(b.dataset.tab)));
document.querySelectorAll("[data-preset]").forEach((b) => b.addEventListener("click", () => {
  queryEl.value = b.dataset.preset;
  queryEl.focus();
}));
formEl.addEventListener("submit", (e) => { e.preventDefault(); runPlan(); });
budgetEl.addEventListener("blur", () => {
  const v = parseSmartBudget(budgetEl.value);
  if (v > 0) budgetEl.value = v.toLocaleString("vi-VN");
});
document.getElementById("copyBtn").addEventListener("click", async () => {
  if (lastOutputText && navigator.clipboard) await navigator.clipboard.writeText(lastOutputText);
});
document.getElementById("printBtn").addEventListener("click", () => window.print());
fetch("/api/health").then((r) => {
  if (r.ok) { statusPill.className = "ui-status"; statusText.textContent = "Sẵn sàng tư vấn"; }
}).catch(() => {
  statusPill.className = "ui-status is-err"; statusText.textContent = "Mất kết nối";
});
'''

_DOCK_HTML = '''    <section class="ui-concierge-dock ui-no-print" aria-label="Thiết lập yêu cầu">
      <form id="planForm">
        <div class="ui-booking-strip">
          <div class="ui-booking-cell"><div class="demo-cell-main"><label for="budgetInput">Ngân sách tối đa (VNĐ)</label><input id="budgetInput" class="ui-num" type="text" value="2.500.000" placeholder="Ví dụ: 2tr5" /></div></div>
          <div class="ui-booking-cell"><div class="demo-cell-main"><label for="modeSelect">Chế độ xử lý</label><select id="modeSelect"><option value="Tiêu chuẩn">Tiêu chuẩn</option><option value="Tiết kiệm">Tiết kiệm</option></select></div></div>
          <div class="ui-booking-cell"><div class="demo-cell-main"><label for="scopeNote">Phạm vi áp dụng</label><input id="scopeNote" type="text" value="Trong ngày" readonly /></div></div>
          <div style="display:flex;align-items:center;padding:8px 12px;"><button type="submit" class="ui-btn ui-btn-cta" id="submitBtn">Tạo đề xuất ngay</button></div>
        </div>
        <div class="demo-composer">
          <label for="queryInput" class="ui-hidden">Mô tả nhu cầu của bạn</label>
          <textarea id="queryInput" maxlength="2000" placeholder="Nhập yêu cầu cụ thể của bạn để tạo lộ trình chi tiết…"></textarea>
          <div class="demo-composer-foot"><span style="font-size:12.5px;color:var(--fg-muted);">Hỗ trợ nhập tiền nhanh kiểu 2tr5, 3 triệu rưỡi</span></div>
        </div>
      </form>
      <div class="demo-presets">
        <button type="button" class="ui-btn" data-preset="Lập lịch trình 1 ngày tối ưu thời gian di chuyển, ngân sách 2tr5.">Kịch bản chuẩn: Tối ưu 1 ngày</button>
        <button type="button" class="ui-btn" data-preset="Kiểm tra trường hợp vượt ngưỡng ngân sách cho phép.">Kịch bản biên: Vượt ngân sách</button>
      </div>
    </section>'''

_WORKSPACE_HTML = '''    <div class="ui-tabs-bar ui-no-print" role="tablist">
      <button type="button" class="ui-tab-btn active" role="tab" data-tab="explore">Danh mục gợi ý</button>
      <button type="button" class="ui-tab-btn" role="tab" data-tab="result">Kết quả đề xuất</button>
    </div>
    <section id="panelExplore" class="ui-tab-panel ui-no-print">
      <div class="demo-catalog">
        <article class="ui-panel"><h3 style="margin-top:0">Phân tích mục tiêu</h3><p style="margin-bottom:0;color:var(--fg-muted)">Tách yêu cầu tự nhiên thành từng mốc thời gian kiểm chứng được.</p></article>
        <article class="ui-panel"><h3 style="margin-top:0">Kiểm soát chi phí</h3><p style="margin-bottom:0;color:var(--fg-muted)">Tính toán bằng code tất định và xuất phiếu tổng hợp rõ ràng.</p></article>
      </div>
    </section>
    <section id="panelResult" class="ui-tab-panel ui-hidden">
      <div class="ui-workspace">
        <div class="ui-panel" id="timelineRoot"><p style="margin:0;color:var(--fg-muted)">Chưa có dữ liệu. Hãy nhập yêu cầu phía trên và bấm Tạo đề xuất ngay.</p></div>
        <aside class="ui-sticky-aside">
          <section class="ui-panel" style="padding:0;" id="costRoot"></section>
          <section class="ui-panel ui-no-print"><details><summary style="cursor:pointer;font-weight:700;">Nhật ký thực thi hệ thống</summary><p id="traceRoot" style="margin:8px 0 0;color:var(--fg-muted);">Chưa có dữ liệu</p></details></section>
        </aside>
      </div>
    </section>'''


def build_index_html(title: str) -> str:
    """Ghép trang HTML hoàn chỉnh cho `concierge-demo` đạt chuẩn WCAG AA và Anti-Slop."""
    return f'''<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap&subset=vietnamese" rel="stylesheet" />
  <link rel="stylesheet" href="/styles.css" />
</head>
<body>
  <header class="ui-topbar-glass ui-no-print">
    <div class="ui-topbar-inner">
      <strong class="ui-display">{title}</strong>
      <div style="display:flex;gap:8px;align-items:center;">
        <span id="statusPill" class="ui-status"><span class="ui-dot" aria-hidden="true"></span><span id="statusText">Đang kiểm tra…</span></span>
        <button type="button" class="ui-btn" id="copyBtn">Sao chép</button>
        <button type="button" class="ui-btn" id="printBtn">In A4</button>
      </div>
    </div>
  </header>
  <section class="ui-hero ui-no-print">
    <div class="ui-hero-scrim" aria-hidden="true"></div>
    <div class="ui-hero-content">
      <h1 class="ui-display demo-hero-title">{title}</h1>
      <p class="demo-hero-sub">Trợ lý lập kế hoạch từng bước, kiểm tra ràng buộc ngân sách và hiển thị nhật ký thực thi minh bạch.</p>
    </div>
  </section>
  <main class="ui-shell">
{_DOCK_HTML}
{_WORKSPACE_HTML}
  </main>
  <script src="/app.js"></script>
</body>
</html>
'''
