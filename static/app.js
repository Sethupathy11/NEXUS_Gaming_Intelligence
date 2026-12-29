const $ = id => document.getElementById(id);

let selectedRam = 16;
let gpuDatabase = [];

const gameImages = {
  "grand theft auto v": "271590",
  "gta v": "271590",
  "red dead redemption 2": "1174180",
  "cyberpunk 2077": "1091500",
  "elden ring": "1245620",
  "forza horizon 5": "1551360",
  "hogwarts legacy": "990080",
  "the witcher 3": "292030",
  "god of war": "1593500",
  "days gone": "1259420",
  "pubg": "578080",
  "counter-strike 2": "730",
  "apex legends": "1172470",
  "resident evil 4": "2050650",
  "ghost of tsushima": "2215430",
  "starfield": "1716740"
};

// ---------------- NAVIGATION ----------------

function openPage(name) {
  document.querySelectorAll(".page").forEach(page => {
    page.classList.remove("active");
  });

  const page = $(name + "Page");
  if (page) page.classList.add("active");

  document.querySelectorAll(".rail-btn[data-page]").forEach(btn => {
    btn.classList.toggle("active", btn.dataset.page === name);
  });

  window.scrollTo({ top: 0, behavior: "smooth" });
}

document.querySelectorAll(".rail-btn[data-page]").forEach(btn => {
  btn.addEventListener("click", () => openPage(btn.dataset.page));
});

document.querySelectorAll("[data-goto]").forEach(btn => {
  btn.addEventListener("click", () => openPage(btn.dataset.goto));
});

// ---------------- TOAST ----------------

function notify(message, error = false) {
  const toast = $("toast");
  toast.textContent = message;
  toast.style.borderColor = error ? "#ff8585" : "#e9a2ad";
  toast.classList.add("show");

  clearTimeout(window.toastTimer);
  window.toastTimer = setTimeout(() => {
    toast.classList.remove("show");
  }, 3000);
}

// ---------------- SAFE HTML ----------------

function safe(value) {
  return String(value ?? "").replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;",
    '"': "&quot;", "'": "&#39;"
  }[ch]));
}

// ---------------- API ----------------

async function getJSON(url) {
  const response = await fetch(url);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed");
  return data;
}

async function postJSON(url, body) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });

  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed");
  return data;
}

// ---------------- GPU PICKER ----------------

function setupGpuPicker(searchId, hiddenId, menuId, wrapperId) {
  const search = $(searchId);
  const hidden = $(hiddenId);
  const menu = $(menuId);
  const wrapper = $(wrapperId);

  if (!search || !hidden || !menu || !wrapper) return;

  function render(query) {
    const q = query.toLowerCase().trim();
    const matches = gpuDatabase
      .filter(g => g.toLowerCase().includes(q))
      .slice(0, 100);

    menu.innerHTML = matches.length
      ? matches.map(g => `
          <button type="button" class="gpu-option" data-value="${safe(g)}">
            ${safe(g)}
          </button>
        `).join("")
      : `<div class="gpu-empty">No GPU found</div>`;
  }

  search.addEventListener("focus", () => {
    render(search.value);
    wrapper.classList.add("open");
  });

  search.addEventListener("input", () => {
    hidden.value = "";
    render(search.value);
    wrapper.classList.add("open");
  });

  menu.addEventListener("click", e => {
    const option = e.target.closest("[data-value]");
    if (!option) return;

    hidden.value = option.dataset.value;
    search.value = option.dataset.value;
    wrapper.classList.remove("open");
  });

  search.addEventListener("keydown", e => {
    if (e.key === "Enter") {
      e.preventDefault();
      menu.querySelector(".gpu-option")?.click();
    }
    if (e.key === "Escape") wrapper.classList.remove("open");
  });

  document.addEventListener("click", e => {
    if (!wrapper.contains(e.target)) wrapper.classList.remove("open");
  });
}

// ---------------- RAM ----------------

document.querySelectorAll("[data-ram]").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("[data-ram]").forEach(b => {
      b.classList.remove("selected");
    });
    btn.classList.add("selected");
    selectedRam = Number(btn.dataset.ram);
  });
});

// ---------------- GAME IMAGE ----------------

function coverFor(name) {
  const key = String(name || "").toLowerCase();
  const appId = gameImages[key];
  return appId
    ? `https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/${appId}/header.jpg`
    : "";
}

// ---------------- RESULT CARDS ----------------

function renderCards(items, type) {
  if (!items || !items.length) {
    return `<div class="empty-state">No matching games found.</div>`;
  }

  return items.map(item => {
    const name = item.name || "Unknown Game";
    const image = coverFor(name);

    let info = "";

    if (type === "finder") {
      info = `
        <small>${safe(item.fps ?? "—")} FPS · ${safe(item.min_ram ?? "—")} GB RAM</small>
      `;
    } else {
      info = `
        <small>Similarity: ${safe(item.similarity ?? "—")}%</small>
      `;
    }

    return `
      <article class="game-result">
        ${
          image
            ? `<img src="${image}" alt="${safe(name)}" loading="lazy"
                 onerror="this.style.display='none'">`
            : `<div class="game-image-fallback">${safe(name.charAt(0))}</div>`
        }
        <div class="game-result-info">
          <b>${safe(name)}</b>
          ${info}
        </div>
      </article>
    `;
  }).join("");
}

// ---------------- INITIAL LOAD ----------------

async function initialize() {
  try {
    const status = await getJSON("/api/status");
    const options = await getJSON("/api/options");

    $("gamesCount").textContent =
      Number(status.games || 0).toLocaleString();

    $("gpuCount").textContent =
      Number(status.gpus || 0).toLocaleString();

    $("modelStatus").textContent =
      status.saved_model ? "SAVED" : "READY";

    $("mae").textContent =
      status.mae != null ? status.mae : "—";

    const games = options.games || [];
    gpuDatabase = options.gpus || [];

    $("gamesList").innerHTML = games.map(game =>
      `<option value="${safe(game)}"></option>`
    ).join("");

    setupGpuPicker("gpuSearch", "gpu", "gpuOptions", "gpuPicker");
    setupGpuPicker(
      "finderGpuSearch",
      "finderGpu",
      "finderGpuOptions",
      "finderGpuPicker"
    );

    notify("Welcome to NEXUS Gaming!");

  } catch (error) {
    notify("Backend connection error: " + error.message, true);
  }
}

// ---------------- FPS PREDICTION ----------------

$("predictBtn").addEventListener("click", async () => {
  const btn = $("predictBtn");

  const game = $("game").value.trim();
  const gpu = $("gpu").value;
  const cpu = $("cpu").value;

  if (!game) return notify("Select a game first.", true);
  if (!gpu) return notify("Select your graphics card.", true);

  btn.disabled = true;
  btn.textContent = "ANALYSING...";

  try {
    const result = await postJSON("/api/predict", {
      game,
      gpu,
      cpu,
      ram: selectedRam
    });

    $("emptyResult").classList.add("hidden");
    $("predictionOutput").classList.remove("hidden");

    $("resultGame").textContent = result.game || game;
    $("fpsValue").textContent = result.fps ?? "--";
    $("performanceLabel").textContent =
      result.performance || "ESTIMATED PERFORMANCE";

    $("resultGpu").textContent = result.gpu || gpu;
    $("resultCpu").textContent = result.cpu || cpu || "Not selected";
    $("resultMae").textContent =
      result.mae != null ? result.mae : "—";

    const fps = Math.max(0, Number(result.fps) || 0);
    $("fpsMeter").style.width = Math.min(100, fps / 180 * 100) + "%";

    notify("FPS prediction completed!");

  } catch (error) {
    notify(error.message, true);
  } finally {
    btn.disabled = false;
    btn.textContent = "PREDICT FPS →";
  }
});

// ---------------- GAME FINDER ----------------

$("findBtn").addEventListener("click", async () => {
  const btn = $("findBtn");
  const gpu = $("finderGpu").value;

  if (!gpu) return notify("Select your GPU first.", true);

  btn.disabled = true;
  btn.textContent = "SEARCHING...";

  $("finderResults").innerHTML =
    `<div class="empty-state">Analysing your hardware...</div>`;

  try {
    const result = await postJSON("/api/recommend", {
      gpu,
      cpu: $("finderCpu").value,
      ram: Number($("finderRam").value)
    });

    $("finderResults").innerHTML =
      renderCards(result.items || [], "finder");

    notify("Game recommendations loaded!");

  } catch (error) {
    $("finderResults").innerHTML =
      `<div class="empty-state">Could not load recommendations.</div>`;
    notify(error.message, true);
  } finally {
    btn.disabled = false;
    btn.textContent = "FIND GAMES →";
  }
});

// ---------------- SIMILAR GAMES ----------------

$("similarBtn").addEventListener("click", async () => {
  const btn = $("similarBtn");
  const game = $("similarGame").value.trim();

  if (!game) return notify("Enter a game name.", true);

  btn.disabled = true;
  btn.textContent = "SEARCHING...";

  $("similarResults").innerHTML =
    `<div class="empty-state">Finding similar games...</div>`;

  try {
    const result = await postJSON("/api/similar", { game });

    $("similarResults").innerHTML =
      renderCards(result.items || [], "similar");

    notify("Similar games loaded!");

  } catch (error) {
    $("similarResults").innerHTML =
      `<div class="empty-state">Could not find similar games.</div>`;
    notify(error.message, true);
  } finally {
    btn.disabled = false;
    btn.textContent = "FIND SIMILAR →";
  }
});

// ---------------- HOME SEARCH ----------------

$("globalSearch").addEventListener("keydown", e => {
  if (e.key !== "Enter") return;

  const query = e.target.value.trim();
  if (!query) return;

  $("similarGame").value = query;
  openPage("similar");
  $("similarBtn").click();
});

// ---------------- START ----------------

initialize();