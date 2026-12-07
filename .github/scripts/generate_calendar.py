import os
import re
import urllib.request
from datetime import datetime

USERNAME = os.environ.get("USERNAME", "Sohan-2807")
OUT_FILE = "contribution-calendar-365.svg"


def fetch_contributions(username: str) -> list[tuple[str, int]]:
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8")
    raw_days = re.findall(r'<td[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d+)"', html)
    if not raw_days:
        raise RuntimeError("No contribution cells found in GitHub response")
    return sorted(set(raw_days), key=lambda x: x[0])


def build_svg(days: list[tuple[str, int]]) -> str:
    weeks = []
    current_week = [None] * 7
    for date_str, level in days:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        dow = (dt.weekday() + 1) % 7  # Sun=0 .. Sat=6
        if dow == 0 and any(current_week):
            weeks.append(current_week)
            current_week = [None] * 7
        current_week[dow] = (date_str, int(level))
    if any(current_week):
        weeks.append(current_week)

    weeks = weeks[-53:]

    cell = 11
    gap = 3.5
    step = cell + gap
    pad_l, pad_t = 36, 62
    w = int(pad_l + len(weeks) * step + 26)
    h = int(pad_t + 7 * step + 40)

    colors = {
        0: "#161b22",
        1: "#0e4429",
        2: "#006d32",
        3: "#26a641",
        4: "#39d353",
    }

    month_labels = []
    last_month = None
    for col_idx, wk in enumerate(weeks):
        first_valid = next((d for d in wk if d is not None), None)
        if first_valid:
            dt = datetime.strptime(first_valid[0], "%Y-%m-%d")
            m_name = dt.strftime("%b")
            if m_name != last_month:
                x = pad_l + col_idx * step
                month_labels.append(
                    f'<text x="{x:.1f}" y="{pad_t - 10}" fill="#64748B" font-size="10" class="mono">{m_name}</text>'
                )
                last_month = m_name

    col_groups = []
    num_cols = len(weeks)
    for col_idx, wk in enumerate(weeks):
        x = pad_l + col_idx * step
        rects = []
        for row_idx, item in enumerate(wk):
            if item is None:
                continue
            date_str, level = item
            y = pad_t + row_idx * step
            delay = (col_idx + row_idx * 1.5) * 0.05
            fill = colors.get(level, "#161b22")
            glow_class = "cell-glow" if level >= 2 else "cell-dim"
            rects.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" '
                f'fill="{fill}" class="{glow_class}" style="animation-delay: {delay:.2f}s">'
                f'<title>{date_str} (level {level})</title></rect>'
            )
        col_groups.append("".join(rects))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" height="100%">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050608"/>
      <stop offset="100%" stop-color="#080D14"/>
    </linearGradient>
    <linearGradient id="beam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#39d353" stop-opacity="0"/>
      <stop offset="50%" stop-color="#39d353" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#39d353" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="grid-clip">
      <rect x="{pad_l - 4}" y="{pad_t - 4}" width="{num_cols * step + 8:.1f}" height="{7 * step + 4:.1f}" rx="4"/>
    </clipPath>
    <filter id="green-glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>
  <style>
    .mono {{ font-family: "IBM Plex Mono", "JetBrains Mono", monospace; }}
    .sans {{ font-family: "Inter", "Segoe UI", sans-serif; }}
    .cell-dim {{
      opacity: 0.12;
      animation: revealDim 8s ease-in-out infinite;
    }}
    .cell-glow {{
      opacity: 0.12;
      animation: revealGlow 8s ease-in-out infinite;
    }}
    @keyframes revealDim {{
      0% {{ opacity: 0.12; }}
      10% {{ opacity: 1; }}
      82% {{ opacity: 1; }}
      95%, 100% {{ opacity: 0.12; }}
    }}
    @keyframes revealGlow {{
      0% {{ opacity: 0.12; filter: none; }}
      8% {{ opacity: 1; filter: drop-shadow(0 0 7px #39d353); }}
      22% {{ opacity: 1; filter: drop-shadow(0 0 2px #26a641); }}
      82% {{ opacity: 1; filter: drop-shadow(0 0 2px #26a641); }}
      95%, 100% {{ opacity: 0.12; filter: none; }}
    }}
    .scanner {{
      animation: scanSweep 8s linear infinite;
    }}
    @keyframes scanSweep {{
      0% {{ transform: translateX({pad_l - 80}px) skewX(-32deg); opacity: 0; }}
      3% {{ opacity: 1; }}
      38% {{ transform: translateX({pad_l + num_cols * step + 60}px) skewX(-32deg); opacity: 1; }}
      40%, 100% {{ transform: translateX({pad_l + num_cols * step + 60}px) skewX(-32deg); opacity: 0; }}
    }}
  </style>

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="url(#bg)" stroke="#1E293B" stroke-width="1.5"/>

  <circle cx="22" cy="26" r="4" fill="#39d353" filter="url(#green-glow)"/>
  <text x="34" y="30" fill="#E2E8F0" font-size="13" font-weight="700" class="sans" letter-spacing="0.5">CONTRIBUTION</text>
  <text x="{w - 22}" y="30" fill="#39d353" font-size="11" text-anchor="end" class="mono">LIVE</text>

  <text x="26" y="{pad_t + 1 * step + 9:.1f}" fill="#64748B" font-size="9" text-anchor="end" class="mono">Mon</text>
  <text x="26" y="{pad_t + 3 * step + 9:.1f}" fill="#64748B" font-size="9" text-anchor="end" class="mono">Wed</text>
  <text x="26" y="{pad_t + 5 * step + 9:.1f}" fill="#64748B" font-size="9" text-anchor="end" class="mono">Fri</text>

  {"".join(month_labels)}

  {"".join(col_groups)}

  <g clip-path="url(#grid-clip)">
    <rect x="0" y="{pad_t - 10}" width="26" height="{7 * step + 20:.1f}" fill="url(#beam)" class="scanner"/>
  </g>

  <g transform="translate({w - 148}, {h - 24})">
    <text x="0" y="9" fill="#64748B" font-size="9" class="mono">Less</text>
    <rect x="28" y="0" width="9" height="9" rx="2" fill="#161b22"/>
    <rect x="40" y="0" width="9" height="9" rx="2" fill="#0e4429"/>
    <rect x="52" y="0" width="9" height="9" rx="2" fill="#006d32"/>
    <rect x="64" y="0" width="9" height="9" rx="2" fill="#26a641"/>
    <rect x="76" y="0" width="9" height="9" rx="2" fill="#39d353"/>
    <text x="90" y="9" fill="#64748B" font-size="9" class="mono">More</text>
  </g>
</svg>
'''


def main():
    days = fetch_contributions(USERNAME)
    svg = build_svg(days)
    with open(OUT_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print(f"Generated {OUT_FILE} ({len(days)} days)")


if __name__ == "__main__":
    main()
