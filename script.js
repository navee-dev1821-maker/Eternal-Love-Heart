(() => {
  "use strict";

  const DEFAULT_CONFIG = {
    backgroundColor: "#050008",
    heartColor: "#FFD700",
    heartCoreColor: "#FFF6CC",
    primaryTextColor: "#FF1E4D",
    secondaryTextColor: "#FFF4D2",
    senderName: "YOUR_NAME",
    receiverName: "SPECIAL_PERSON",
    centerMessage: "I LOVE YOU",
    footerMessage: "Forever Yours",
    customMessages: [],
    drawDurationSec: 3.2,
    messageRevealIntervalSec: 0.35,
    pulseSpeed: 2.4,
    pulseAmplitude: 0.026,
    starCount: 70,
    floatingParticleCount: 44,
    sparkleCount: 26,
  };

  const MULTILINGUAL_MESSAGES = [
    { language: "English", text: "I Love You", relX: -0.40, relY: -0.40, fontSize: 13.5 },
    { language: "French", text: "Je t'aime", relX: 0.40, relY: -0.40, fontSize: 13.5 },
    { language: "Tamil", text: "நான் உன்னை காதலிக்கிறேன்", relX: 0.0, relY: -0.26, fontSize: 12 },
    { language: "Spanish", text: "Te amo", relX: -0.58, relY: -0.16, fontSize: 13.5 },
    { language: "Italian", text: "Ti amo", relX: 0.58, relY: -0.16, fontSize: 13.5 },
    { language: "German", text: "Ich liebe dich", relX: -0.46, relY: 0.30, fontSize: 13 },
    { language: "Japanese", text: "愛してる", relX: 0.46, relY: 0.30, fontSize: 13.5 },
    { language: "Chinese", text: "我爱你", relX: -0.25, relY: 0.48, fontSize: 13.5 },
    { language: "Korean", text: "사랑해", relX: 0.25, relY: 0.48, fontSize: 13.5 },
    { language: "Russian", text: "Я тебя люблю", relX: 0.0, relY: 0.65, fontSize: 13 },
  ];

  const EXTRA_SLOTS = [
    [-0.34, -0.52],
    [0.34, -0.52],
    [-0.22, 0.28],
    [0.22, 0.28],
  ];

  function easeOutCubic(t) {
    const c = Math.max(0, Math.min(1, t));
    return 1 - (1 - c) ** 3;
  }

  function heartPoint(t) {
    const x = 16 * Math.sin(t) ** 3;
    const y = -(
      13 * Math.cos(t) -
      5 * Math.cos(2 * t) -
      2 * Math.cos(3 * t) -
      Math.cos(4 * t)
    );
    return { x: x / 16.5, y: (y - 2.0) / 16.5 };
  }

  function hexToRgba(hex, alpha) {
    const clean = hex.replace("#", "");
    if (clean.length !== 6) return `rgba(255, 215, 0, ${alpha})`;
    const r = parseInt(clean.slice(0, 2), 16);
    const g = parseInt(clean.slice(2, 4), 16);
    const b = parseInt(clean.slice(4, 6), 16);
    return `rgba(${r}, ${g}, ${b}, ${Math.max(0, Math.min(1, alpha))})`;
  }

  const canvas = document.getElementById("heartCanvas");
  const ctx = canvas.getContext("2d");

  let config = { ...DEFAULT_CONFIG };
  let width = window.innerWidth;
  let height = window.innerHeight;
  let dpr = Math.min(window.devicePixelRatio || 1, 2);

  const HALF_STEPS = 170;
  const rightCurve = Array.from({ length: HALF_STEPS + 1 }, (_, i) =>
    heartPoint((Math.PI * i) / HALF_STEPS)
  );
  const leftCurve = Array.from({ length: HALF_STEPS + 1 }, (_, i) =>
    heartPoint((-Math.PI * i) / HALF_STEPS)
  );

  let stars = [];
  let particles = [];
  let sparkles = [];
  let displayMessages = [];
  let startTime = performance.now();
  let lastTime = startTime;

  function buildDisplayMessages() {
    const list = [...MULTILINGUAL_MESSAGES];
    config.customMessages.slice(0, EXTRA_SLOTS.length).forEach((text, idx) => {
      const cleaned = text.trim();
      if (cleaned) {
        const [relX, relY] = EXTRA_SLOTS[idx];
        list.push({ language: "Custom", text: cleaned, relX, relY, fontSize: 12.5 });
      }
    });
    displayMessages = list;
  }

  function spawnParticle(initial = false) {
    const colors = [config.heartColor, config.secondaryTextColor, config.primaryTextColor];
    return {
      x: Math.random() * width,
      y: initial ? Math.random() * height : height * (0.65 + Math.random() * 0.4),
      vx: (Math.random() - 0.5) * 16,
      vy: -(14 + Math.random() * 22),
      size: 1.3 + Math.random() * 2.3,
      life: initial ? Math.random() * 2.5 : 0,
      maxLife: 4.0 + Math.random() * 4.0,
      swayPhase: Math.random() * Math.PI * 2,
      color: colors[Math.floor(Math.random() * colors.length)],
    };
  }

  function spawnSparkle(x, y, size = 7) {
    if (sparkles.length >= config.sparkleCount * 2) return;
    const colors = [config.heartCoreColor, config.heartColor, config.secondaryTextColor];
    sparkles.push({
      x,
      y,
      size,
      life: 0,
      maxLife: 0.45 + Math.random() * 0.6,
      color: colors[Math.floor(Math.random() * colors.length)],
    });
  }

  function initScene() {
    const starColors = [config.secondaryTextColor, config.heartColor, "#FFE4E1"];
    stars = Array.from({ length: config.starCount }, () => ({
      nx: Math.random(),
      ny: Math.random(),
      radius: 0.8 + Math.random() * 1.4,
      phase: Math.random() * Math.PI * 2,
      speed: 1.2 + Math.random() * 2.2,
      color: starColors[Math.floor(Math.random() * starColors.length)],
    }));

    particles = Array.from({ length: config.floatingParticleCount }, () => spawnParticle(true));
    sparkles = [];
    buildDisplayMessages();
  }

  function resizeCanvas() {
    width = window.innerWidth;
    height = window.innerHeight;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
    canvas.style.width = `${width}px`;
    canvas.style.height = `${height}px`;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function heartGeometry(elapsed) {
    const cx = width * 0.5;
    const cy = height * 0.45;
    const isNarrow = width < 640;
    const baseScale = Math.min(width * (isNarrow ? 0.42 : 0.34), height * 0.33);

    if (elapsed >= config.drawDurationSec) {
      const pt = (elapsed - config.drawDurationSec) * config.pulseSpeed;
      const heartbeat = 0.65 * Math.sin(pt) + 0.35 * Math.sin(2 * pt - 0.6);
      return { cx, cy, scale: baseScale * (1 + config.pulseAmplitude * heartbeat) };
    }
    return { cx, cy, scale: baseScale };
  }

  function updateParticles(dt, elapsed) {
    for (let i = 0; i < particles.length; i += 1) {
      const p = particles[i];
      p.life += dt;
      p.x += (p.vx + Math.sin(elapsed * 1.6 + p.swayPhase) * 10) * dt;
      p.y += p.vy * dt;
      if (p.life >= p.maxLife || p.y < -20) {
        particles[i] = spawnParticle(false);
      }
    }

    sparkles = sparkles.filter((s) => {
      s.life += dt;
      return s.life < s.maxLife;
    });

    if (elapsed >= config.drawDurationSec && sparkles.length < config.sparkleCount && Math.random() < 0.35) {
      const { cx, cy, scale } = heartGeometry(elapsed);
      const pt = heartPoint(Math.random() * Math.PI * 2);
      spawnSparkle(
        cx + pt.x * scale + (Math.random() - 0.5) * 12,
        cy + pt.y * scale + (Math.random() - 0.5) * 12,
        4.5 + Math.random() * 4.5
      );
    }
  }

  function strokeCurve(points, cx, cy, scale, lineWidth, strokeStyle, shadowBlur = 0, shadowColor = "transparent") {
    if (points.length < 2) return;
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(cx + points[0].x * scale, cy + points[0].y * scale);
    for (let i = 1; i < points.length; i += 1) {
      ctx.lineTo(cx + points[i].x * scale, cy + points[i].y * scale);
    }
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.lineWidth = lineWidth;
    ctx.strokeStyle = strokeStyle;
    ctx.shadowBlur = shadowBlur;
    ctx.shadowColor = shadowColor;
    ctx.stroke();
    ctx.restore();
  }

  function renderFrame(now) {
    const dt = Math.min(0.05, Math.max(0.001, (now - lastTime) / 1000));
    lastTime = now;
    const elapsed = (now - startTime) / 1000;

    updateParticles(dt, elapsed);

    // Background fill
    ctx.fillStyle = config.backgroundColor;
    ctx.fillRect(0, 0, width, height);

    // Subtle radial romantic vignette
    const vignette = ctx.createRadialGradient(
      width * 0.5,
      height * 0.45,
      10,
      width * 0.5,
      height * 0.45,
      Math.max(width, height) * 0.65
    );
    vignette.addColorStop(0, "rgba(74, 12, 52, 0.16)");
    vignette.addColorStop(1, "rgba(5, 0, 8, 0)");
    ctx.fillStyle = vignette;
    ctx.fillRect(0, 0, width, height);

    // 1. Twinkling stars
    for (const s of stars) {
      const twinkle = 0.3 + 0.7 * (0.5 + 0.5 * Math.sin(elapsed * s.speed + s.phase));
      ctx.fillStyle = hexToRgba(s.color, twinkle);
      ctx.beginPath();
      ctx.arc(s.nx * width, s.ny * height, s.radius, 0, Math.PI * 2);
      ctx.fill();
    }

    // 2. Floating particles
    for (const p of particles) {
      const alpha = Math.sin((p.life / p.maxLife) * Math.PI) * 0.85;
      ctx.fillStyle = hexToRgba(p.color, alpha);
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size * (0.7 + 0.3 * alpha), 0, Math.PI * 2);
      ctx.fill();
    }

    // 3. Symmetrical glowing golden heart
    const { cx, cy, scale } = heartGeometry(elapsed);
    const drawProgress = Math.min(1, elapsed / Math.max(0.2, config.drawDurationSec));
    const stepCount = Math.max(2, Math.floor(easeOutCubic(drawProgress) * HALF_STEPS) + 1);
    const rSlice = rightCurve.slice(0, stepCount);
    const lSlice = leftCurve.slice(0, stepCount);

    const glowBoost = drawProgress >= 1 ? 0.88 + 0.12 * Math.sin(elapsed * config.pulseSpeed) : 1;

    strokeCurve(rSlice, cx, cy, scale, 11, hexToRgba(config.heartColor, 0.18 * glowBoost), 22, config.heartColor);
    strokeCurve(lSlice, cx, cy, scale, 11, hexToRgba(config.heartColor, 0.18 * glowBoost), 22, config.heartColor);

    strokeCurve(rSlice, cx, cy, scale, 5.5, hexToRgba(config.heartColor, 0.45 * glowBoost), 12, config.heartColor);
    strokeCurve(lSlice, cx, cy, scale, 5.5, hexToRgba(config.heartColor, 0.45 * glowBoost), 12, config.heartColor);

    strokeCurve(rSlice, cx, cy, scale, 2.8, config.heartColor, 8, config.heartColor);
    strokeCurve(lSlice, cx, cy, scale, 2.8, config.heartColor, 8, config.heartColor);

    strokeCurve(rSlice, cx, cy, scale, 1.2, config.heartCoreColor);
    strokeCurve(lSlice, cx, cy, scale, 1.2, config.heartCoreColor);

    // Comet tips during draw phase
    if (drawProgress < 1) {
      for (const tip of [rSlice[rSlice.length - 1], lSlice[lSlice.length - 1]]) {
        const tx = cx + tip.x * scale;
        const ty = cy + tip.y * scale;
        ctx.save();
        ctx.fillStyle = config.heartCoreColor;
        ctx.shadowBlur = 16;
        ctx.shadowColor = config.heartColor;
        ctx.beginPath();
        ctx.arc(tx, ty, 3.8, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
        if (Math.random() < 0.45) {
          spawnSparkle(tx, ty, 5 + Math.random() * 5);
        }
      }
    }

    // 4. 4-point diamond sparkles
    for (const sp of sparkles) {
      const alpha = Math.sin((sp.life / sp.maxLife) * Math.PI);
      const d = sp.size * alpha;
      if (d <= 0.6) continue;
      ctx.save();
      ctx.strokeStyle = hexToRgba(sp.color, alpha);
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(sp.x - d, sp.y);
      ctx.lineTo(sp.x + d, sp.y);
      ctx.moveTo(sp.x, sp.y - d);
      ctx.lineTo(sp.x, sp.y + d);
      ctx.stroke();
      ctx.restore();
    }

    // 5. Progressive multilingual messages inside the heart
    const msgStart = config.drawDurationSec * 0.55;
    const fontScale = Math.max(0.66, Math.min(1.35, scale / 260));
    if (elapsed > msgStart) {
      ctx.save();
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      displayMessages.forEach((msg, idx) => {
        const appearAt = msgStart + idx * config.messageRevealIntervalSec;
        if (elapsed < appearAt) return;
        const fade = Math.min(1, (elapsed - appearAt) / 0.85);
        const shimmer = 0.88 + 0.12 * Math.sin(elapsed * 2.0 + idx * 0.9);
        const alpha = easeOutCubic(fade) * shimmer;

        const isPrimary = idx % 2 === 0;
        const color = isPrimary ? config.primaryTextColor : config.secondaryTextColor;
        const mx = cx + msg.relX * scale * 0.78;
        const my = cy + msg.relY * scale * 0.76 + Math.sin(elapsed * 1.4 + idx) * 2.5;
        const fsize = Math.max(9, Math.round(msg.fontSize * fontScale));

        ctx.font = `${isPrimary ? "700" : "italic 500"} ${fsize}px "Cormorant Garamond", Georgia, serif`;
        ctx.fillStyle = hexToRgba(color, alpha);
        ctx.shadowBlur = 10;
        ctx.shadowColor = hexToRgba(color, alpha * 0.8);
        ctx.fillText(msg.text, mx, my);
      });
      ctx.restore();
    }

    // 6. Center message & dedication
    const centerStart = config.drawDurationSec * 0.72;
    if (elapsed > centerStart) {
      const fade = easeOutCubic(Math.min(1, (elapsed - centerStart) / 1.0));
      const glowPulse = 0.85 + 0.15 * Math.sin(elapsed * config.pulseSpeed);
      const centerSize = Math.max(16, Math.round(26 * (scale / 260)));

      ctx.save();
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.font = `700 ${centerSize}px "Cinzel", Georgia, serif`;
      ctx.fillStyle = hexToRgba(config.heartColor, fade);
      ctx.shadowBlur = 20 * glowPulse;
      ctx.shadowColor = hexToRgba(config.heartColor, fade * 0.9);
      ctx.fillText(config.centerMessage, cx, cy - 4);

      ctx.shadowBlur = 0;
      ctx.fillStyle = hexToRgba(config.secondaryTextColor, fade * 0.9);
      ctx.fillText(config.centerMessage, cx, cy - 4.5);

      if (config.senderName.trim() || config.receiverName.trim()) {
        const dedSize = Math.max(9, Math.round(11.5 * (scale / 260)));
        ctx.font = `italic 600 ${dedSize}px "Cormorant Garamond", Georgia, serif`;
        ctx.fillStyle = hexToRgba(config.secondaryTextColor, fade * 0.88);
        ctx.fillText(`${config.senderName}  ♥  ${config.receiverName}`, cx, cy + centerSize * 0.95);
      }
      ctx.restore();
    }

    // 7. Footer message
    const footerStart = config.drawDurationSec * 0.95;
    if (elapsed > footerStart) {
      const fade = easeOutCubic(Math.min(1, (elapsed - footerStart) / 1.0));
      const fy = height < 640 ? height - 66 : height - 46;
      const footerSize = Math.max(14, Math.round(18 * (scale / 260)));

      ctx.save();
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.font = `italic 600 ${footerSize}px "Cormorant Garamond", Georgia, serif`;
      ctx.fillStyle = hexToRgba(config.heartColor, fade);
      ctx.shadowBlur = 12;
      ctx.shadowColor = hexToRgba(config.heartColor, fade * 0.75);
      ctx.fillText(config.footerMessage, cx, fy);
      ctx.restore();
    }

    requestAnimationFrame(renderFrame);
  }

  function restartAnimation() {
    startTime = performance.now();
    lastTime = startTime;
    initScene();
  }

  // Modal & controls wiring
  const restartBtn = document.getElementById("restartBtn");
  const customizeBtn = document.getElementById("customizeBtn");
  const fullscreenBtn = document.getElementById("fullscreenBtn");
  const modal = document.getElementById("customizeModal");
  const closeModalBtn = document.getElementById("closeModalBtn");
  const cancelModalBtn = document.getElementById("cancelModalBtn");
  const resetDefaultsBtn = document.getElementById("resetDefaultsBtn");
  const customizeForm = document.getElementById("customizeForm");

  const senderInput = document.getElementById("senderInput");
  const receiverInput = document.getElementById("receiverInput");
  const centerInput = document.getElementById("centerInput");
  const footerInput = document.getElementById("footerInput");
  const customMessagesInput = document.getElementById("customMessagesInput");
  const bgColorInput = document.getElementById("bgColorInput");
  const heartColorInput = document.getElementById("heartColorInput");
  const primaryColorInput = document.getElementById("primaryColorInput");
  const secondaryColorInput = document.getElementById("secondaryColorInput");

  function openModal() {
    senderInput.value = config.senderName;
    receiverInput.value = config.receiverName;
    centerInput.value = config.centerMessage;
    footerInput.value = config.footerMessage;
    customMessagesInput.value = config.customMessages.join("\n");
    bgColorInput.value = config.backgroundColor;
    heartColorInput.value = config.heartColor;
    primaryColorInput.value = config.primaryTextColor;
    secondaryColorInput.value = config.secondaryTextColor;
    modal.hidden = false;
  }

  function closeModal() {
    modal.hidden = true;
  }

  restartBtn.addEventListener("click", restartAnimation);
  customizeBtn.addEventListener("click", openModal);
  closeModalBtn.addEventListener("click", closeModal);
  cancelModalBtn.addEventListener("click", closeModal);

  modal.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
  });

  resetDefaultsBtn.addEventListener("click", () => {
    config = { ...DEFAULT_CONFIG };
    document.body.style.backgroundColor = config.backgroundColor;
    closeModal();
    restartAnimation();
  });

  customizeForm.addEventListener("submit", (e) => {
    e.preventDefault();
    config.senderName = senderInput.value.trim();
    config.receiverName = receiverInput.value.trim();
    config.centerMessage = centerInput.value.trim() || "I LOVE YOU";
    config.footerMessage = footerInput.value.trim() || "Forever Yours";
    config.customMessages = customMessagesInput.value
      .split(/\r?\n/)
      .map((line) => line.trim())
      .filter(Boolean);
    config.backgroundColor = bgColorInput.value;
    config.heartColor = heartColorInput.value;
    config.primaryTextColor = primaryColorInput.value;
    config.secondaryTextColor = secondaryColorInput.value;

    document.body.style.backgroundColor = config.backgroundColor;
    closeModal();
    restartAnimation();
  });

  fullscreenBtn.addEventListener("click", () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen?.().catch(() => {});
    } else {
      document.exitFullscreen?.().catch(() => {});
    }
  });

  window.addEventListener("resize", resizeCanvas);
  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !modal.hidden) closeModal();
  });

  resizeCanvas();
  initScene();
  requestAnimationFrame(renderFrame);
})();
