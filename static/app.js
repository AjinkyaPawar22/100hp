const form = document.querySelector("#check-form");
const button = document.querySelector("#check-button");
const input = document.querySelector("#url");
const progress = document.querySelector("#progress");
const progressStep = document.querySelector("#progress-step");
const buttonLabel = button.textContent;
const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let stepTimer;

// Examples start a check straight away.
document.querySelectorAll("[data-example]").forEach((example) => {
  example.addEventListener("click", () => {
    input.value = example.dataset.example;
    form.requestSubmit();
  });
});

form.addEventListener("submit", () => {
  input.value = input.value.trim();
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
});

// The browser may restore a page mid-check when the visitor goes back.
window.addEventListener("pageshow", () => {
  clearInterval(stepTimer);
  progress.hidden = true;
  button.disabled = false;
  button.textContent = buttonLabel;
});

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
  }, 1600);
};

document.querySelectorAll("[data-copy-code]").forEach((copy) => {
  copy.addEventListener("click", () => {
    copyText(copy, copy.parentElement.querySelector("code").textContent);
  });
});
document.querySelector("[data-copy-link]")?.addEventListener("click", (event) => {
  copyText(event.currentTarget, window.location.href.split("#")[0]);
});
document.querySelector("[data-print]")?.addEventListener("click", () => window.print());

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
  const colours = ["#4ade80", "#f2f5f3", "#facc15"];
  const pieces = Array.from({ length: 80 }, () => ({
    x: Math.random() * canvas.width,
    y: -20 - Math.random() * canvas.height * 0.35,
    size: 5 + Math.random() * 6,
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
      context.fillRect(piece.x, piece.y, piece.size, piece.size * 0.6);
    }
    if (now - started < 2400) requestAnimationFrame(draw);
    else canvas.remove();
  };
  requestAnimationFrame(draw);
}
