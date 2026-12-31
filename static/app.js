const form = document.querySelector("#check-form");
const button = document.querySelector("#check-button");
const input = document.querySelector("#url");
const progress = document.querySelector("#progress");
const progressStep = document.querySelector("#progress-step");
const buttonLabel = button.textContent;
const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let stepTimer;

// The example starts a check straight away.
document.querySelectorAll("[data-example]").forEach((example) => {
  example.addEventListener("click", () => {
    input.value = example.dataset.example;
    form.requestSubmit();
  });
});

const showProgress = () => {
  button.disabled = true;
  button.textContent = button.dataset.checking;
  const steps = form.dataset.scanSteps.split("|");
  let index = 0;
  const showStep = () => {
    progressStep.textContent = steps[Math.min(index, steps.length - 1)];
    index += 1;
  };
  progress.hidden = false;
  showStep();
  clearInterval(stepTimer);
  stepTimer = setInterval(showStep, 1100);
};

form.addEventListener("submit", () => {
  input.value = input.value.trim();
  showProgress();
});

document.querySelectorAll("[data-check-again]").forEach((link) => {
  link.addEventListener("click", (event) => {
    if (event.ctrlKey || event.metaKey || event.shiftKey) return;
    showProgress();
    window.scrollTo(0, 0);
  });
});

// The browser may restore a page mid-check when the visitor goes back.
window.addEventListener("pageshow", () => {
  clearInterval(stepTimer);
  progress.hidden = true;
  button.disabled = false;
  button.textContent = buttonLabel;
});

// Links and reloads should not force another fresh scan.
if (new URLSearchParams(window.location.search).has("fresh")) {
  const clean = new URL(window.location.href);
  clean.searchParams.delete("fresh");
  window.history.replaceState(null, "", clean);
}

const copyText = async (trigger, value) => {
  const original = trigger.textContent;
  try {
    await navigator.clipboard.writeText(value);
  } catch {
    window.prompt(original, value);
    return;
  }
  trigger.textContent = trigger.dataset.copied;
  trigger.disabled = true;
  setTimeout(() => {
    trigger.textContent = original;
    trigger.disabled = false;
  }, 2400);
};

document.querySelectorAll("[data-copy-code]").forEach((copy) => {
  copy.addEventListener("click", () => {
    copyText(copy, copy.parentElement.querySelector("code").textContent);
  });
});

// Controls that only work with JavaScript stay hidden without it.
document.querySelectorAll("[data-needs-js]").forEach((element) => { element.hidden = false; });

document.querySelectorAll("[data-copy-from]").forEach((copy) => {
  copy.addEventListener("click", () => {
    const source = document.getElementById(copy.dataset.copyFrom);
    const platform = document.querySelector("[data-platform-picker]")?.value
      || source.dataset.unknownPlatform;
    const report = source.textContent.replace("{platform}", platform);
    copyText(copy, `${report} ${window.location.href.split("#")[0]}`);
  });
});

// Light and dark mode. Follows the device until the visitor chooses.
const root = document.documentElement;
const deviceIsDark = window.matchMedia("(prefers-color-scheme: dark)");
const isDark = () => (root.dataset.theme ? root.dataset.theme === "dark" : deviceIsDark.matches);
const colourBrowserBar = () => {
  if (!root.dataset.theme) return;
  document.querySelectorAll('meta[name="theme-color"]').forEach((meta) => {
    meta.content = isDark() ? "#17123d" : "#63c1f5";
  });
};
colourBrowserBar();
document.querySelector("[data-theme-switch]").addEventListener("click", () => {
  root.dataset.theme = isDark() ? "light" : "dark";
  try { localStorage.setItem("theme", root.dataset.theme); } catch { /* private mode */ }
  colourBrowserBar();
});

// Show only the fix steps for the visitor's platform, and remember the choice.
const picker = document.querySelector("[data-platform-picker]");
if (picker) {
  const storage = {
    get: () => { try { return localStorage.getItem("platform"); } catch { return null; } },
    set: (value) => { try { localStorage.setItem("platform", value); } catch { /* private mode */ } },
  };
  const showPlatform = () => {
    document.querySelectorAll("[data-platform]").forEach((row) => {
      row.hidden = picker.value !== "" && row.dataset.platform !== picker.value;
    });
  };
  const saved = storage.get();
  if ([...picker.options].some((option) => option.value === saved)) picker.value = saved;
  showPlatform();
  picker.addEventListener("change", () => {
    storage.set(picker.value);
    showPlatform();
  });
}

document.querySelector("[data-copy-link]")?.addEventListener("click", (event) => {
  copyText(event.currentTarget, window.location.href.split("#")[0]);
});
document.querySelector("[data-print]")?.addEventListener("click", () => window.print());

// Printed reports include the folded checks.
let unfolded = [];
window.addEventListener("beforeprint", () => {
  unfolded = [...document.querySelectorAll(".folded:not([open])")];
  unfolded.forEach((section) => { section.open = true; });
});
window.addEventListener("afterprint", () => {
  unfolded.forEach((section) => { section.open = false; });
});

// Tell screen reader users the report is ready.
if (!window.location.hash) document.querySelector(".report h1")?.focus({ preventScroll: true });

// Small celebration for grade A.
const score = Number(document.querySelector("[data-score]")?.dataset.score);
if (score >= 90 && !calm) {
  const canvas = document.createElement("canvas");
  canvas.className = "confetti";
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  document.body.append(canvas);
  const context = canvas.getContext("2d");
  const colours = ["#f0305a", "#3b9dff", "#ffc933", "#a66bff", "#2fc25b"];
  const pieces = Array.from({ length: 80 }, () => ({
    x: Math.random() * canvas.width,
    y: -20 - Math.random() * canvas.height * 0.35,
    size: 8,
    speed: 2 + Math.random() * 4,
    drift: Math.random() * 3 - 1.5,
    colour: colours[Math.floor(Math.random() * colours.length)],
  }));
  const started = performance.now();
  const draw = (now) => {
    context.clearRect(0, 0, canvas.width, canvas.height);
    for (const piece of pieces) {
      piece.y += piece.speed;
      piece.x += piece.drift;
      context.fillStyle = piece.colour;
      context.fillRect(piece.x, piece.y, piece.size, piece.size);
    }
    if (now - started < 2400) requestAnimationFrame(draw);
    else canvas.remove();
  };
  requestAnimationFrame(draw);
}
