"use strict";

const chat = document.getElementById("chat");
const welcome = document.getElementById("welcome");
const form = document.getElementById("composer");
const input = document.getElementById("question");
const send = document.getElementById("send");
const reset = document.getElementById("reset");
const statusPill = document.getElementById("status");
const statusText = document.getElementById("status-text");
const banner = document.getElementById("banner");

const STATUS_LABELS = {
  answered: ["Đã trả lời", "ok"],
  insufficient_evidence: ["Chưa đủ căn cứ", "warn"],
  invalid_json: ["Phản hồi không hợp lệ", "bad"],
};

const ERROR_LABELS = {
  generator_unconfigured: "Chưa cấu hình endpoint model.",
  generator_unreachable: "Không kết nối được endpoint model.",
  generator_model_unavailable: "Model đã chọn không còn khả dụng.",
  generator_wrong_revision: "Model không đúng revision đóng băng.",
  generator_timeout: "Model phản hồi quá lâu, vui lòng thử lại.",
  generator_invalid_response: "Model trả về dữ liệu không hợp lệ.",
  generator_rate_limited: "Endpoint model đang giới hạn số request, vui lòng thử lại sau.",
  generator_model_mismatch: "Endpoint trả về model khác model đã cấu hình.",
  local_pipeline_unavailable: "Pipeline tra cứu cục bộ chưa sẵn sàng.",
};

const state = { pending: false };

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = text;
  return node;
}

function statusBadge(status) {
  const [label, tone] = STATUS_LABELS[status] || [status || "Không rõ", "neutral"];
  return el("span", `badge ${tone}`, label);
}

function validityBadge(validity) {
  const value = validity || "Chưa xác minh";
  let tone = "neutral";
  if (value === "Còn hiệu lực") tone = "ok";
  else if (value === "Hết hiệu lực" || value === "Chưa có hiệu lực") tone = "bad";
  return el("span", `badge ${tone}`, value);
}

function reference(location) {
  if (!location) return "Nguồn không xác định";
  const parts = [];
  if (location.document_name || location.document_number) {
    parts.push([location.document_name, location.document_number].filter(Boolean).join(" "));
  }
  if (location.article) parts.push(location.article);
  if (location.clause) parts.push(`Khoản ${location.clause}`);
  if (location.point) parts.push(`Điểm ${location.point}`);
  return parts.join(", ") || "Nguồn không xác định";
}

function pages(location) {
  if (!location || !location.page_start) return "";
  return location.page_end && location.page_end !== location.page_start
    ? `tr. ${location.page_start}–${location.page_end}`
    : `tr. ${location.page_start}`;
}

function citationCard(claim, index) {
  const location = claim.location || {};
  const card = el("div", "citation");

  const top = el("div", "citation-top");
  top.append(
    el("span", "citation-ref", `Trích dẫn ${index}: ${reference(location)}`),
    validityBadge(location.validity),
  );

  const metaParts = [pages(location), claim.source ? `Nguồn ${claim.source}` : ""].filter(Boolean);
  const meta = el("div", "citation-meta", metaParts.join(" · "));

  card.append(top, meta);
  if (claim.text) card.append(el("p", "citation-claim", claim.text));
  if (claim.quote) card.append(el("blockquote", "citation-quote", `“${claim.quote}”`));
  if (claim.clause_intro) {
    const intro = claim.clause_intro;
    card.append(el("div", "citation-meta", `${reference(intro.location)} · Nguồn ${intro.source}`));
    card.append(el("blockquote", "citation-quote", `“${intro.quote}”`));
  }
  return card;
}

function sourceItem(source) {
  const item = el("div", "source");
  const head = el("div", "source-head");
  const title = el("span", "source-title", reference(source));
  const meta = el("span", null, [
    source.source,
    typeof source.score === "number" ? `điểm ${source.score.toFixed(3)}` : "",
    pages(source),
    source.validity || "",
  ].filter(Boolean).join(" · "));
  head.append(title, meta);
  item.append(head);
  if (source.content) item.append(el("p", "source-content", source.content));
  return item;
}

function sourcesPanel(sources) {
  if (!Array.isArray(sources) || sources.length === 0) return null;
  const details = el("details", "sources");
  details.append(el("summary", null, `Nguồn tham chiếu (${sources.length})`));
  for (const source of sources) details.append(sourceItem(source));
  return details;
}

function assistantMessage() {
  const message = el("div", "msg assistant");
  const bubble = el("div", "bubble");
  message.append(bubble);
  chat.append(message);
  return { message, bubble };
}

function loadingBubble() {
  const bubble = el("div", "bubble");
  const loading = el("div", "loading");
  const dots = el("span", "dots");
  dots.append(el("span"), el("span"), el("span"));
  loading.append(dots, el("span", null, "Đang tra cứu và kiểm chứng nguồn…"));
  bubble.append(loading);
  return bubble;
}

function renderAnswer(payload) {
  const { bubble } = assistantMessage();
  const head = el("div", "answer-head");
  head.append(
    statusBadge(payload.status),
    el("span", "citation-meta", payload.run_id ? `Run ${payload.run_id}` : ""),
  );
  bubble.append(head);
  bubble.append(el("p", "answer-text", payload.answer || "Không có nội dung trả lời."));

  const claims = Array.isArray(payload.claims) ? payload.claims : [];
  if (claims.length) {
    const list = el("div", "citations");
    claims.forEach((claim, index) => list.append(citationCard(claim, index + 1)));
    bubble.append(list);
  } else if (payload.status === "insufficient_evidence") {
    bubble.append(el("div", "citation-meta", "Không có nhận định nào vượt kiểm tra nguồn và NLI."));
  }

  const sources = sourcesPanel(payload.sources);
  if (sources) bubble.append(sources);
  scrollToLatest();
}

function renderError(detail) {
  const { bubble } = assistantMessage();
  bubble.append(el("span", "badge bad", "Lỗi"));
  const label = ERROR_LABELS[detail] || detail || "Đã xảy ra lỗi không xác định.";
  bubble.append(el("div", "error-box", label));
  if (!(detail in ERROR_LABELS)) {
    bubble.append(el("div", "citation-meta", "Chi tiết: " + String(detail)));
  }
  scrollToLatest();
}

function renderUser(text) {
  const message = el("div", "msg user");
  message.append(el("div", "bubble", text));
  chat.append(message);
  scrollToLatest();
}

function scrollToLatest() {
  const last = chat.lastElementChild;
  if (last) last.scrollIntoView({ behavior: "smooth", block: "end" });
}

function setPending(pending) {
  state.pending = pending;
  send.disabled = pending;
  input.disabled = pending;
  send.textContent = pending ? "Đang gửi…" : "Gửi";
}

function grow() {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 160) + "px";
}

async function ask(question) {
  const text = question.trim();
  if (!text || state.pending) return;

  if (welcome.parentNode === chat) welcome.remove();
  renderUser(text);
  input.value = "";
  grow();
  setPending(true);

  const { bubble } = assistantMessage();
  bubble.replaceWith(loadingBubble());

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 120000);
  try {
    const response = await fetch("/v1/answer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: text }),
      signal: controller.signal,
    });
    let data = null;
    try {
      data = await response.json();
    } catch (error) {
      data = null;
    }
    chat.lastElementChild.remove();
    if (!response.ok) {
      const detail = data && data.detail ? data.detail : `HTTP ${response.status}`;
      renderError(detail);
      return;
    }
    renderAnswer(data || {});
  } catch (error) {
    chat.lastElementChild.remove();
    renderError(error.name === "AbortError" ? "Yêu cầu quá thời gian chờ." : "Không gửi được câu hỏi.");
  } finally {
    clearTimeout(timer);
    setPending(false);
    input.focus();
  }
}

function showBanner(notes) {
  if (!notes.length) return;
  banner.textContent = "";
  notes.forEach((note, index) => {
    if (index) banner.append(el("br"));
    banner.append(el("strong", null, note.title + " "), el("span", null, note.text));
  });
  banner.classList.remove("hidden");
}

async function checkHealth() {
  statusPill.className = "status";
  statusText.textContent = "Đang kiểm tra…";
  try {
    const response = await fetch("/health/ready", { headers: { Accept: "application/json" } });
    const data = await response.json();
    if (response.ok && data.ready) {
      statusPill.classList.add("ready");
      const model = (data.generator && data.generator.model) || "model";
      const name = String(model).split("/").pop();
      const short = name.length > 22 ? name.slice(0, 21) + "…" : name;
      statusText.textContent = `Sẵn sàng · ${short}`;
      statusText.title = model;
    } else {
      statusPill.classList.add("degraded");
      statusText.textContent = "Chưa sẵn sàng";
    }
    const generator = data.generator || {};
    const notes = [];
    if (data.run_mode === "exploratory" || data.reproducible === false) {
      notes.push({
        title: "Run exploratory.",
        text: `Run ${data.run_id || "này"} dùng endpoint free, không pin được revision/quantization/decoding; `
          + "kết quả có thể thay đổi và không tái lập.",
      });
    }
    if (generator.substitute) {
      notes.push({
        title: "Đang dùng model override.",
        text: `${generator.model} khác model của profile (${generator.profile_model}); `
          + "chưa có đánh giá cho model này.",
      });
    }
    showBanner(notes);
  } catch (error) {
    statusPill.classList.add("down");
    statusText.textContent = "Không kết nối được API";
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  ask(input.value);
});

input.addEventListener("input", grow);
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    ask(input.value);
  }
});

document.getElementById("examples").addEventListener("click", (event) => {
  const button = event.target.closest("button.example");
  if (button) ask(button.textContent);
});

reset.addEventListener("click", () => {
  if (state.pending) return;
  chat.replaceChildren(welcome);
  input.value = "";
  grow();
  input.focus();
});

checkHealth();
input.focus();
