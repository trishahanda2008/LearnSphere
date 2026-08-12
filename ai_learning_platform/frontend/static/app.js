/* ================================================================
   LearnSphere — frontend logic (vanilla JS, no build step)
   Voice uses the browser's built-in Web Speech API:
     - SpeechRecognition  -> speech-to-text (mic)
     - speechSynthesis    -> text-to-speech (spoken replies)
   Zero API keys required. Works in Chrome/Edge best.
   ================================================================ */

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);
const api = (path, opts) => fetch(path, opts).then((r) => r.json());
const getUser = () => ($("#user").value || "student1").trim();

let lastWeakSkills = []; // carried from quiz -> career guidance

/* ---------- Tabs ---------- */
$$(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    $$(".tab").forEach((t) => t.classList.remove("active"));
    $$(".panel").forEach((p) => p.classList.remove("active"));
    tab.classList.add("active");
    $("#" + tab.dataset.tab).classList.add("active");
    if (tab.dataset.tab === "career") renderStrengthChips();
    if (tab.dataset.tab === "progress") loadProgress();
  });
});

/* ================================================================
   VOICE HELPERS
   ================================================================ */
const synth = window.speechSynthesis;
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;
let recognizing = false;

function speak(text, onEnd) {
  if (!synth) { if (onEnd) onEnd(); return; }
  synth.cancel();
  const u = new SpeechSynthesisUtterance(text);
  u.rate = 1.02; u.pitch = 1.0;
  const prefer = synth.getVoices().find((v) => /en-IN|Indian|en-GB|en-US/.test(v.lang + v.name));
  if (prefer) u.voice = prefer;
  setOrb("speaking", "Speaking…");
  u.onend = () => { setOrb("idle", "Tap the mic to speak"); if (onEnd) onEnd(); };
  synth.speak(u);
}

function setOrb(state, statusText) {
  const orb = $("#orb");
  if (orb) orb.className = "orb " + state;
  if (statusText) $("#voice-status").textContent = statusText;
}

/* ================================================================
   AI TUTOR
   ================================================================ */
function addBubble(text, who, meta) {
  const wrap = document.createElement("div");
  wrap.className = "msg " + who;
  const b = document.createElement("div");
  b.className = "bubble";
  b.textContent = text;
  if (meta) {
    const m = document.createElement("span");
    m.className = "meta";
    m.textContent = meta;
    b.appendChild(m);
  }
  wrap.appendChild(b);
  $("#chat").appendChild(wrap);
  $("#chat").scrollTop = $("#chat").scrollHeight;
}

let tutorHistory = [];

async function sendTutor(text) {
  text = (text || $("#chat-input").value).trim();
  if (!text) return;
  addBubble(text, "user");
  tutorHistory.push({ role: "user", content: text });
  $("#chat-input").value = "";
  setOrb("thinking", "Thinking…");

  try {
    const res = await api("/api/tutor", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, history: tutorHistory }),
    });
    const meta = res.source ? `source: ${res.source}` : "";
    addBubble(res.reply, "bot", meta);
    tutorHistory.push({ role: "assistant", content: res.reply });
    logProgress("tutor", res.topic || "general");

    if ($("#speak-reply").checked) speak(res.reply);
    else setOrb("idle", "Tap the mic to speak");
  } catch (e) {
    addBubble("Sorry — could not reach the tutor service.", "bot");
    setOrb("idle", "Tap the mic to speak");
  }
}

$("#send-btn").addEventListener("click", () => sendTutor());
$("#chat-input").addEventListener("keydown", (e) => { if (e.key === "Enter") sendTutor(); });

/* Mic button -> speech to text -> send */
$("#mic-btn").addEventListener("click", () => {
  if (!SR) {
    setOrb("idle", "Voice input not supported in this browser (try Chrome).");
    return;
  }
  if (recognizing) { recognition.stop(); return; }

  recognition = new SR();
  recognition.lang = "en-IN";
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;

  recognition.onstart = () => { recognizing = true; $("#mic-btn").classList.add("on"); setOrb("listening", "Listening…"); };
  recognition.onerror = () => { recognizing = false; $("#mic-btn").classList.remove("on"); setOrb("idle", "Didn't catch that. Try again."); };
  recognition.onend = () => { recognizing = false; $("#mic-btn").classList.remove("on"); };
  recognition.onresult = (ev) => {
    const said = ev.results[0][0].transcript;
    sendTutor(said);
  };
  recognition.start();
});

/* ================================================================
   SKILL ASSESSMENT
   ================================================================ */
let currentQuiz = null;

async function loadQuizTopics() {
  const { topics } = await api("/api/quiz/topics");
  $("#quiz-topic").innerHTML = topics.map((t) => `<option>${t}</option>`).join("");
}

$("#quiz-start").addEventListener("click", async () => {
  const topic = $("#quiz-topic").value;
  const data = await api("/api/quiz?topic=" + encodeURIComponent(topic));
  currentQuiz = data;
  $("#quiz-result").innerHTML = "";
  $("#quiz-area").innerHTML = data.questions.map((q, i) => `
    <div class="qcard">
      <h4>Q${i + 1}. ${q.q}</h4>
      ${q.options.map((o, j) => `
        <label class="opt"><input type="radio" name="q${i}" value="${j}" /> ${o}</label>
      `).join("")}
    </div>
  `).join("") + `<button id="quiz-submit" class="primary">Submit Answers</button>`;

  $("#quiz-submit").addEventListener("click", submitQuiz);
});

async function submitQuiz() {
  const answers = currentQuiz.questions.map((_, i) => {
    const sel = document.querySelector(`input[name="q${i}"]:checked`);
    return sel ? parseInt(sel.value) : -1;
  });
  const res = await api("/api/quiz/grade", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic: currentQuiz.topic, answers }),
  });
  lastWeakSkills = res.weak_skills || [];
  logProgress("quiz", res.topic, res.percent);

  const bandClass = res.band === "Strong" ? "good" : res.band === "Developing" ? "warn" : "bad";
  $("#quiz-result").innerHTML = `
    <div class="result-box">
      <div class="score-big">${res.percent}%</div>
      <span class="pill ${bandClass}">${res.band}</span>
      <span class="pill">${res.score}/${res.total} correct</span>
      ${res.weak_skills.length ? `<p>Focus areas: <b>${res.weak_skills.join(", ")}</b></p>` : "<p>No weak areas — great job!</p>"}
      <div>${res.review.map((r) => `
        <div class="review-item">
          ${r.is_correct ? '<span class="ok">&#10004;</span>' : '<span class="no">&#10008;</span>'}
          ${r.q}<br/>
          <small>Your answer: ${r.your_answer} · Correct: ${r.correct_answer}</small>
        </div>`).join("")}
      </div>
      <p style="margin-top:12px;color:var(--muted)">Your weak areas were sent to Career Guidance →</p>
    </div>`;
  $("#quiz-area").innerHTML = "";
}

/* ================================================================
   CAREER GUIDANCE
   ================================================================ */
const ALL_SKILLS = [
  "functions", "loops", "variables", "conditionals", "data structures",
  "ml basics", "neural networks", "complexity", "http", "sql", "stack", "queue",
];
let selectedStrengths = new Set();

function renderStrengthChips() {
  // Pre-select everything NOT flagged weak in the last quiz (i.e. strengths).
  if (selectedStrengths.size === 0 && lastWeakSkills.length) {
    ALL_SKILLS.forEach((s) => { if (!lastWeakSkills.includes(s)) selectedStrengths.add(s); });
  }
  $("#strength-chips").innerHTML = ALL_SKILLS.map((s) =>
    `<span class="chip ${selectedStrengths.has(s) ? "on" : ""}" data-skill="${s}">${s}</span>`
  ).join("");
  $$("#strength-chips .chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      const s = chip.dataset.skill;
      if (selectedStrengths.has(s)) selectedStrengths.delete(s);
      else selectedStrengths.add(s);
      chip.classList.toggle("on");
    });
  });
}

$("#career-go").addEventListener("click", async () => {
  const res = await api("/api/careers", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ strengths: [...selectedStrengths] }),
  });
  $("#career-result").innerHTML = res.recommendations.map((c) => `
    <div class="card">
      <h3>${c.title}</h3>
      <div class="match-bar"><div class="match-fill" style="width:${c.match}%"></div></div>
      <small>${c.match}% skill match</small>
      <p style="font-size:13.5px;color:var(--muted)">${c.why}</p>
      <b style="font-size:13px">Next steps</b>
      <ul>${c.next_steps.map((n) => `<li>${n}</li>`).join("")}</ul>
    </div>`).join("");
  logProgress("career", "guidance");
});

/* ================================================================
   PLACEMENT PREP (interview practice)
   ================================================================ */
async function loadRoles() {
  const { roles } = await api("/api/interview/roles");
  $("#role-select").innerHTML = roles.map((r) => `<option>${r}</option>`).join("");
}

$("#role-start").addEventListener("click", async () => {
  const role = $("#role-select").value;
  const data = await api("/api/interview?role=" + encodeURIComponent(role));
  $("#interview-area").innerHTML = data.questions.map((q, i) => `
    <div class="iq" data-i="${i}">
      <div class="q">Q${i + 1}. ${q.q}</div>
      <div class="btns">
        <button class="ghost speak-q">🔊 Hear question</button>
        <button class="ghost answer-q">🎤 Answer by voice</button>
        <button class="ghost reveal">💡 Reveal pointer</button>
      </div>
      <div class="transcript"></div>
      <div class="hint">${q.hint}</div>
    </div>`).join("");

  $$("#interview-area .iq").forEach((card, i) => {
    const q = data.questions[i];
    card.querySelector(".speak-q").addEventListener("click", () => speak(q.q));
    card.querySelector(".reveal").addEventListener("click", () =>
      card.querySelector(".hint").classList.toggle("show"));
    card.querySelector(".answer-q").addEventListener("click", () =>
      answerByVoice(card.querySelector(".transcript")));
  });
  logProgress("interview", role);
});

function answerByVoice(target) {
  if (!SR) { target.textContent = "Voice input not supported (try Chrome)."; return; }
  const rec = new SR();
  rec.lang = "en-IN"; rec.interimResults = false;
  target.textContent = "🎙 Listening…";
  rec.onresult = (ev) => { target.textContent = "You said: " + ev.results[0][0].transcript; };
  rec.onerror = () => { target.textContent = "Didn't catch that."; };
  rec.start();
}

/* ================================================================
   PROGRESS
   ================================================================ */
async function logProgress(event, detail, score) {
  try {
    await api("/api/progress", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ user: getUser(), event, detail, score }),
    });
  } catch (e) { /* non-critical */ }
}

async function loadProgress() {
  const data = await api("/api/progress/" + encodeURIComponent(getUser()));
  const events = (data.events || []).slice().reverse();
  const area = $("#progress-area");
  if (!events.length) { area.innerHTML = `<p class="empty">No activity yet. Use the tutor, take a quiz, or practice interviews.</p>`; return; }

  // fetch a fresh recommendation via a no-op progress ping
  const ping = await api("/api/progress", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user: getUser(), event: "view" }),
  });

  area.innerHTML = `
    <div class="log">
      ${events.slice(0, 15).map((e) => `
        <div class="log-item"><span>${labelEvent(e.event)} ${e.detail ? "· " + e.detail : ""}</span>
        <span>${e.score != null ? e.score + "%" : ""}</span></div>`).join("")}
    </div>
    <div class="next-topics">
      <b>Recommended next topics</b>
      <div class="chips" style="margin-top:8px">
        ${(ping.recommend_next || []).map((t) => `<span class="chip">${t}</span>`).join("") || '<span class="empty">All caught up!</span>'}
      </div>
    </div>`;
}

function labelEvent(e) {
  return ({ tutor: "🎓 Tutor", quiz: "📝 Quiz", career: "🧭 Career", interview: "💼 Interview", view: "👀 Visit" })[e] || e;
}

$("#progress-refresh").addEventListener("click", loadProgress);

/* ================================================================
   INIT
   ================================================================ */
async function init() {
  addBubble("Hi! I'm your AI tutor. Ask me a study question — type it or tap the mic. Try: “What is a loop?”", "bot");
  try {
    const h = await api("/api/health");
    $("#mode-badge").textContent = h.tutor_mode || "offline";
  } catch (e) {}
  loadQuizTopics();
  loadRoles();
  // warm up voices list (some browsers load async)
  if (synth) synth.onvoiceschanged = () => {};
}
init();
