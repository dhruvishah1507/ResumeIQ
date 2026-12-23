"""
Interactive 3D Skill Globe banner for ResumeIQ.
Uses pure HTML5 Canvas and JavaScript inside streamlit.components.v1.html.
"""

import json


DEFAULT_GLOBE_SKILLS = [
    "Python",
    "SQL",
    "Streamlit",
    "Data Analysis",
    "Machine Learning",
    "Project Management",
    "Communication",
    "React",
    "Docker",
    "AWS",
    "Tableau",
    "Leadership",
    "Git",
    "Financial Analysis",
]


def pick_globe_skills(
    skills_by_category: dict[str, list[str]] | None, limit: int = 14
) -> list[str]:
    """Select a balanced sample of ~14 skill names across loaded categories."""
    if not skills_by_category:
        return DEFAULT_GLOBE_SKILLS[:limit]

    picked: list[str] = []
    categories = list(skills_by_category.values())
    max_len = max((len(cat) for cat in categories), default=0)

    # Round-robin across categories so every domain appears on the globe
    for idx in range(max_len):
        for cat_skills in categories:
            if idx < len(cat_skills):
                picked.append(cat_skills[idx])
                if len(picked) >= limit:
                    return picked

    return picked or DEFAULT_GLOBE_SKILLS[:limit]


def build_skill_globe_html(
    skills_by_category: dict[str, list[str]] | None,
    dark_mode: bool = False,
    enable_animations: bool = True,
) -> str:
    """
    Build a large, centered Skill Globe banner with title & tagline above it,
    ~14 non-overlapping skill names, an orbit ring, and mouse drag-to-rotate.
    """
    skills = pick_globe_skills(skills_by_category, limit=14)
    skills_json = json.dumps(skills)
    enabled_js = "true" if enable_animations else "false"

    if dark_mode:
        palette = {
            "banner_bg": "linear-gradient(135deg, rgba(13, 20, 43, 0.92) 0%, rgba(30, 20, 62, 0.92) 100%)",
            "border": "rgba(168, 85, 247, 0.45)",
            "shadow": "0 8px 32px rgba(168, 85, 247, 0.18), 0 0 24px rgba(34, 211, 238, 0.12)",
            "title": "#F8FAFC",
            "subtitle": "#CBD5E1",
            "badge_bg": "rgba(30, 27, 75, 0.85)",
            "badge_fg": "#67E8F9",
            "badge_bd": "rgba(34, 211, 238, 0.55)",
            "dot_a": "#22D3EE",
            "dot_b": "#F472B6",
            "dot_c": "#A855F7",
            "line": "rgba(168, 85, 247, 0.35)",
            "orbit": "rgba(34, 211, 238, 0.60)",
            "label": "#F8FAFC",
            "hint": "#A5B4FC",
        }
    else:
        palette = {
            "banner_bg": "linear-gradient(135deg, #FBCFE8 0%, #BFDBFE 100%)",
            "border": "#F9A8D4",
            "shadow": "0 6px 24px rgba(43, 42, 76, 0.08)",
            "title": "#2B2A4C",
            "subtitle": "#2B2A4C",
            "badge_bg": "#FFFFFF",
            "badge_fg": "#BE185D",
            "badge_bd": "#F9A8D4",
            "dot_a": "#1D4ED8",
            "dot_b": "#BE185D",
            "dot_c": "#2B2A4C",
            "line": "rgba(29, 78, 216, 0.25)",
            "orbit": "rgba(190, 24, 93, 0.58)",
            "label": "#2B2A4C",
            "hint": "#1D4ED8",
        }

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet" />
<style>
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  body {{
    background: transparent;
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    overflow: hidden;
  }}
  .banner {{
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    width: 100%;
    padding: 20px 24px 16px 24px;
    border-radius: 18px;
    border: 1px solid {palette["border"]};
    background: {palette["banner_bg"]};
    box-shadow: {palette["shadow"]};
  }}
  .pill {{
    display: inline-block;
    padding: 4px 14px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.06em;
    background: {palette["badge_bg"]};
    color: {palette["badge_fg"]};
    border: 1px solid {palette["badge_bd"]};
    margin-bottom: 8px;
  }}
  h1 {{
    font-family: "Space Grotesk", "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 34px;
    font-weight: 700;
    line-height: 1.15;
    color: {palette["title"]};
    margin-bottom: 6px;
  }}
  p {{
    font-size: 15px;
    line-height: 1.45;
    color: {palette["subtitle"]};
    max-width: 680px;
    margin-bottom: 10px;
  }}
  .globe-wrap {{
    width: 100%;
    max-width: 560px;
    height: 310px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  canvas {{
    width: 560px;
    max-width: 100%;
    height: 310px;
    cursor: grab;
    touch-action: none;
  }}
  canvas.dragging {{
    cursor: grabbing;
  }}
  .hint {{
    margin-top: 4px;
    font-size: 12px;
    font-weight: 600;
    color: {palette["hint"]};
  }}
</style>
</head>
<body>
  <div class="banner">
    <span class="pill">INTERACTIVE 3D SKILL GLOBE</span>
    <h1>📄 ResumeIQ</h1>
    <p>
      Smart Resume Analyzer &amp; Job Matcher — compare your PDF resume against
      job descriptions with clear charts, proof checks, and honest feedback.
    </p>
    <div class="globe-wrap">
      <canvas id="skillGlobe" width="560" height="310" aria-label="Interactive 3D Skill Globe"></canvas>
    </div>
    <div class="hint" id="motionHint">Drag the globe with your mouse to explore skills</div>
  </div>

<script>
(function() {{
  const canvas = document.getElementById("skillGlobe");
  const ctx = canvas.getContext("2d");
  const hintEl = document.getElementById("motionHint");
  const skills = {skills_json};
  const animationsEnabled = {enabled_js};

  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const logicalW = 560;
  const logicalH = 310;
  canvas.width = logicalW * dpr;
  canvas.height = logicalH * dpr;
  ctx.scale(dpr, dpr);

  const cx = logicalW / 2;
  const cy = logicalH / 2;
  const radius = 104;
  const orbitRadius = 138;
  const fov = 360;

  const colors = {{
    dots: [
      {json.dumps(palette["dot_a"])},
      {json.dumps(palette["dot_b"])},
      {json.dumps(palette["dot_c"])}
    ],
    line: {json.dumps(palette["line"])},
    orbit: {json.dumps(palette["orbit"])},
    label: {json.dumps(palette["label"])}
  }};

  // Place ~14 skills evenly on a larger 3D sphere so labels stay readable
  const nodes = skills.map((name, i) => {{
    const y = 1 - ((i + 0.5) / skills.length) * 2;
    const r = Math.sqrt(Math.max(0, 1 - y * y));
    const goldenAngle = Math.PI * (3 - Math.sqrt(5));
    const theta = goldenAngle * i;
    return {{
      name,
      x: Math.cos(theta) * r * radius,
      y: y * radius,
      z: Math.sin(theta) * r * radius,
      color: colors.dots[i % colors.dots.length]
    }};
  }});

  // Connect nearby nodes to form a clean 3D network
  const edges = [];
  const maxDist = radius * 1.15;
  for (let i = 0; i < nodes.length; i++) {{
    for (let j = i + 1; j < nodes.length; j++) {{
      const dx = nodes[i].x - nodes[j].x;
      const dy = nodes[i].y - nodes[j].y;
      const dz = nodes[i].z - nodes[j].z;
      if (Math.hypot(dx, dy, dz) < maxDist) {{
        edges.push([i, j]);
      }}
    }}
  }}

  // Pre-compute points along a tilted 3D orbit ring
  const orbitSteps = 72;
  const orbitPoints = [];
  const orbitTilt = 0.40;
  for (let i = 0; i <= orbitSteps; i++) {{
    const a = (i / orbitSteps) * Math.PI * 2;
    orbitPoints.push({{
      x: Math.cos(a) * orbitRadius,
      y: Math.sin(a) * orbitRadius * Math.sin(orbitTilt),
      z: Math.sin(a) * orbitRadius * Math.cos(orbitTilt)
    }});
  }}

  let rotX = 0.20;
  let rotY = 0.45;
  let isDragging = false;
  let lastX = 0;
  let lastY = 0;
  let rafId = null;

  const motionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  let reducedMotion = motionQuery.matches;

  function shouldAutoSpin() {{
    return animationsEnabled && !reducedMotion;
  }}

  function updateMotionHint() {{
    hintEl.textContent = shouldAutoSpin()
      ? "Drag the globe with your mouse to explore skills"
      : "Auto-rotation paused — drag the globe with your mouse to rotate";
  }}
  updateMotionHint();

  if (motionQuery.addEventListener) {{
    motionQuery.addEventListener("change", (e) => {{
      reducedMotion = e.matches;
      updateMotionHint();
      if (shouldAutoSpin() && rafId === null) {{
        rafId = requestAnimationFrame(tick);
      }} else {{
        draw();
      }}
    }});
  }}

  function rotatePoint(p, rx, ry) {{
    const cosY = Math.cos(ry);
    const sinY = Math.sin(ry);
    const x1 = p.x * cosY - p.z * sinY;
    const z1 = p.z * cosY + p.x * sinY;

    const cosX = Math.cos(rx);
    const sinX = Math.sin(rx);
    const y2 = p.y * cosX - z1 * sinX;
    const z2 = z1 * cosX + p.y * sinX;

    const scale = fov / (fov + z2 + radius);
    return {{
      x: cx + x1 * scale,
      y: cy + y2 * scale,
      z: z2,
      scale
    }};
  }}

  function draw() {{
    ctx.clearRect(0, 0, logicalW, logicalH);

    // Orbit ring
    for (let i = 0; i < orbitPoints.length - 1; i++) {{
      const a = rotatePoint(orbitPoints[i], rotX, rotY);
      const b = rotatePoint(orbitPoints[i + 1], rotX, rotY);
      const front = (a.z + b.z) * 0.5 < 0;
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.strokeStyle = colors.orbit;
      ctx.lineWidth = front ? 2.2 : 1.0;
      ctx.globalAlpha = front ? 0.9 : 0.3;
      ctx.stroke();
    }}
    ctx.globalAlpha = 1;

    const projected = nodes.map((n) => ({{
      ...rotatePoint(n, rotX, rotY),
      name: n.name,
      color: n.color
    }}));

    // Connecting lines
    ctx.strokeStyle = colors.line;
    ctx.lineWidth = 1.15;
    edges.forEach(([i, j]) => {{
      const p1 = projected[i];
      const p2 = projected[j];
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.stroke();
    }});

    // Dots & skill labels (back to front)
    const ordered = [...projected].sort((a, b) => b.z - a.z);
    ctx.textBaseline = "middle";
    ctx.textAlign = "left";

    ordered.forEach((p) => {{
      const depthAlpha = Math.max(0.28, Math.min(1, (radius - p.z) / (2 * radius) + 0.34));
      ctx.globalAlpha = depthAlpha;

      ctx.beginPath();
      ctx.arc(p.x, p.y, 4.2 * p.scale, 0, Math.PI * 2);
      ctx.fillStyle = p.color;
      ctx.fill();

      ctx.font = `600 ${{Math.round(12 * p.scale)}}px "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`;
      ctx.fillStyle = colors.label;
      ctx.fillText(p.name, p.x + 8 * p.scale, p.y);
    }});
    ctx.globalAlpha = 1;
  }}

  function startDrag(x, y) {{
    isDragging = true;
    lastX = x;
    lastY = y;
    canvas.classList.add("dragging");
  }}

  function moveDrag(x, y) {{
    if (!isDragging) return;
    const dx = x - lastX;
    const dy = y - lastY;
    rotY += dx * 0.009;
    rotX += dy * 0.009;
    lastX = x;
    lastY = y;
    draw();
  }}

  function endDrag() {{
    isDragging = false;
    canvas.classList.remove("dragging");
  }}

  canvas.addEventListener("mousedown", (e) => startDrag(e.clientX, e.clientY));
  window.addEventListener("mousemove", (e) => moveDrag(e.clientX, e.clientY));
  window.addEventListener("mouseup", endDrag);

  canvas.addEventListener("touchstart", (e) => {{
    if (e.touches.length > 0) {{
      startDrag(e.touches[0].clientX, e.touches[0].clientY);
    }}
  }}, {{ passive: true }});
  window.addEventListener("touchmove", (e) => {{
    if (isDragging && e.touches.length > 0) {{
      moveDrag(e.touches[0].clientX, e.touches[0].clientY);
    }}
  }}, {{ passive: true }});
  window.addEventListener("touchend", endDrag);

  function tick() {{
    if (!shouldAutoSpin()) {{
      rafId = null;
      draw();
      return;
    }}
    if (!isDragging) {{
      rotY += 0.0042;
    }}
    draw();
    rafId = requestAnimationFrame(tick);
  }}

  if (shouldAutoSpin()) {{
    rafId = requestAnimationFrame(tick);
  }} else {{
    draw();
  }}
}})();
</script>
</body>
</html>
"""
