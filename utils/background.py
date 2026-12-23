"""
Animated background canvas helper for ResumeIQ.
Renders behind all content with pointer-events disabled, respecting theme,
sidebar animation toggle, and prefers-reduced-motion settings.
"""

import json


def build_animated_background_html(
    dark_mode: bool = False, enable_animations: bool = True
) -> str:
    """
    Build HTML + JavaScript for the full-viewport background canvas.

    - Dark mode: aurora waves, twinkling stars, shooting stars, and particles.
    - Light mode: floating pastel pink/blue bubbles and soft sunrise waves.
    """
    mode_js = "dark" if dark_mode else "light"
    enabled_js = "true" if enable_animations else "false"

    return f"""
<canvas id="resumeiq-bg-canvas" aria-hidden="true"></canvas>
<style>
  #resumeiq-bg-canvas {{
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    z-index: 0;
    pointer-events: none;
  }}
</style>
<script>
(function() {{
  if (typeof window.__resumeiqBgCleanup === "function") {{
    window.__resumeiqBgCleanup();
  }}

  const canvas = document.getElementById("resumeiq-bg-canvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");

  const themeMode = {json.dumps(mode_js)};
  const animationsEnabled = {enabled_js};
  const motionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  let reducedMotion = motionQuery.matches;
  let rafId = null;
  let width = 0;
  let height = 0;

  function resize() {{
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }}
  resize();

  // Dark mode state: stars, shooting stars, and connected particles
  const stars = Array.from({{ length: 75 }}, () => ({{
    x: Math.random(),
    y: Math.random(),
    r: 0.6 + Math.random() * 1.6,
    phase: Math.random() * Math.PI * 2,
    speed: 0.015 + Math.random() * 0.025,
  }}));

  const particles = Array.from({{ length: 28 }}, () => ({{
    x: Math.random() * (width || 1200),
    y: Math.random() * (height || 800),
    vx: (Math.random() - 0.5) * 0.35,
    vy: (Math.random() - 0.5) * 0.35,
    r: 1.4 + Math.random() * 1.6,
    color: Math.random() > 0.5 ? "rgba(34, 211, 238, 0.55)" : "rgba(168, 85, 247, 0.55)",
  }}));

  let shootingStar = null;
  let shootCooldown = 140;

  // Light mode state: floating pastel pink and baby blue bubbles
  const bubbles = Array.from({{ length: 24 }}, () => ({{
    x: Math.random() * (width || 1200),
    y: Math.random() * (height || 800),
    r: 14 + Math.random() * 32,
    vy: 0.22 + Math.random() * 0.35,
    drift: Math.random() * Math.PI * 2,
    pink: Math.random() > 0.45,
  }}));

  let time = 0;

  function drawDarkScene(animate) {{
    ctx.clearRect(0, 0, width, height);

    // Drifting aurora waves
    const auroraBands = [
      {{ yBase: height * 0.22, amp: 42, freq: 0.0022, speed: 0.012, color: "rgba(168, 85, 247, 0.14)" }},
      {{ yBase: height * 0.34, amp: 55, freq: 0.0018, speed: -0.009, color: "rgba(34, 211, 238, 0.11)" }},
      {{ yBase: height * 0.46, amp: 36, freq: 0.0026, speed: 0.007, color: "rgba(244, 114, 182, 0.09)" }},
    ];
    auroraBands.forEach((band) => {{
      ctx.beginPath();
      ctx.moveTo(0, height);
      for (let x = 0; x <= width; x += 24) {{
        const y =
          band.yBase +
          Math.sin(x * band.freq + time * band.speed) * band.amp +
          Math.cos(x * band.freq * 0.6 - time * band.speed) * (band.amp * 0.45);
        ctx.lineTo(x, y);
      }}
      ctx.lineTo(width, 0);
      ctx.lineTo(0, 0);
      ctx.closePath();
      ctx.fillStyle = band.color;
      ctx.fill();
    }});

    // Twinkling stars
    stars.forEach((s) => {{
      if (animate) s.phase += s.speed;
      const alpha = 0.25 + 0.65 * (0.5 + 0.5 * Math.sin(s.phase));
      ctx.beginPath();
      ctx.arc(s.x * width, s.y * height, s.r, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(248, 250, 252, ${{alpha.toFixed(2)}})`;
      ctx.fill();
    }});

    // Connected particles
    particles.forEach((p) => {{
      if (animate) {{
        p.x += p.vx;
        p.y += p.vy;
        if (p.x < 0 || p.x > width) p.vx *= -1;
        if (p.y < 0 || p.y > height) p.vy *= -1;
      }}
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = p.color;
      ctx.fill();
    }});

    for (let i = 0; i < particles.length; i++) {{
      for (let j = i + 1; j < particles.length; j++) {{
        const dx = particles[i].x - particles[j].x;
        const dy = particles[i].y - particles[j].y;
        const dist = Math.hypot(dx, dy);
        if (dist < 130) {{
          const alpha = (1 - dist / 130) * 0.22;
          ctx.beginPath();
          ctx.moveTo(particles[i].x, particles[i].y);
          ctx.lineTo(particles[j].x, particles[j].y);
          ctx.strokeStyle = `rgba(34, 211, 238, ${{alpha.toFixed(3)}})`;
          ctx.lineWidth = 1;
          ctx.stroke();
        }}
      }}
    }}

    // Shooting star
    if (animate) {{
      if (!shootingStar) {{
        shootCooldown--;
        if (shootCooldown <= 0) {{
          shootingStar = {{
            x: width * (0.2 + Math.random() * 0.6),
            y: height * (0.05 + Math.random() * 0.25),
            vx: 9,
            vy: 4.5,
            life: 0,
            maxLife: 28,
          }};
          shootCooldown = 180 + Math.floor(Math.random() * 180);
        }}
      }} else {{
        shootingStar.x += shootingStar.vx;
        shootingStar.y += shootingStar.vy;
        shootingStar.life++;
        const fade = 1 - shootingStar.life / shootingStar.maxLife;
        ctx.beginPath();
        ctx.moveTo(shootingStar.x, shootingStar.y);
        ctx.lineTo(shootingStar.x - 42, shootingStar.y - 21);
        ctx.strokeStyle = `rgba(244, 114, 182, ${{Math.max(0, fade).toFixed(2)}})`;
        ctx.lineWidth = 2;
        ctx.stroke();
        if (shootingStar.life >= shootingStar.maxLife) {{
          shootingStar = null;
        }}
      }}
    }}
  }}

  function drawLightScene(animate) {{
    ctx.clearRect(0, 0, width, height);

    // Soft sunrise waves
    const waves = [
      {{ yBase: height * 0.16, amp: 28, freq: 0.0024, speed: 0.01, color: "rgba(251, 207, 232, 0.36)" }},
      {{ yBase: height * 0.84, amp: 32, freq: 0.0020, speed: -0.008, color: "rgba(191, 219, 254, 0.38)" }},
    ];
    waves.forEach((w, idx) => {{
      ctx.beginPath();
      for (let x = 0; x <= width; x += 24) {{
        const y = w.yBase + Math.sin(x * w.freq + time * w.speed) * w.amp;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }}
      if (idx === 0) {{
        ctx.lineTo(width, 0);
        ctx.lineTo(0, 0);
      }} else {{
        ctx.lineTo(width, height);
        ctx.lineTo(0, height);
      }}
      ctx.closePath();
      ctx.fillStyle = w.color;
      ctx.fill();
    }});

    // Floating pastel pink and baby blue bubbles
    bubbles.forEach((b) => {{
      if (animate) {{
        b.y -= b.vy;
        b.drift += 0.012;
        b.x += Math.sin(b.drift) * 0.22;
        if (b.y < -b.r * 2) {{
          b.y = height + b.r * 2;
          b.x = Math.random() * width;
        }}
      }}
      ctx.beginPath();
      ctx.arc(b.x, b.y, b.r, 0, Math.PI * 2);
      ctx.fillStyle = b.pink
        ? "rgba(249, 168, 212, 0.24)"
        : "rgba(191, 219, 254, 0.30)";
      ctx.fill();
      ctx.strokeStyle = b.pink
        ? "rgba(190, 24, 93, 0.14)"
        : "rgba(29, 78, 216, 0.14)";
      ctx.lineWidth = 1;
      ctx.stroke();
    }});
  }}

  function renderFrame() {{
    const animate = animationsEnabled && !reducedMotion;
    if (animate) time += 1;

    if (themeMode === "dark") {{
      drawDarkScene(animate);
    }} else {{
      drawLightScene(animate);
    }}

    if (animate) {{
      rafId = requestAnimationFrame(renderFrame);
    }}
  }}

  function handleResize() {{
    resize();
    if (!animationsEnabled || reducedMotion) {{
      renderFrame();
    }}
  }}

  function handleMotionChange(e) {{
    reducedMotion = e.matches;
    if (rafId !== null) {{
      cancelAnimationFrame(rafId);
      rafId = null;
    }}
    renderFrame();
  }}

  window.addEventListener("resize", handleResize);
  if (motionQuery.addEventListener) {{
    motionQuery.addEventListener("change", handleMotionChange);
  }}

  window.__resumeiqBgCleanup = function() {{
    if (rafId !== null) cancelAnimationFrame(rafId);
    window.removeEventListener("resize", handleResize);
    if (motionQuery.removeEventListener) {{
      motionQuery.removeEventListener("change", handleMotionChange);
    }}
  }};

  renderFrame();
}})();
</script>
"""
