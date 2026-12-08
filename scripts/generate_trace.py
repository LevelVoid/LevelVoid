import html
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone

USERNAME = "LevelVoid"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
IST = timezone(timedelta(hours=5, minutes=30))


def gh_get(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-terminal-card",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def time_ago(iso_str: str) -> str:
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    secs = max(60, int((datetime.now(timezone.utc) - dt).total_seconds()))
    if secs < 3600:
        return f"{secs // 60}m ago"
    if secs < 86400:
        return f"{secs // 3600}h ago"
    return f"{secs // 86400}d ago"


def clip(text: str, max_len: int = 24) -> str:
    return text if len(text) <= max_len else text[: max_len - 1] + "…"


def fetch_live_metrics() -> dict:
    metrics = {
        "pr_count": "20+",
        "repo_count": "60+",
        "stars": "15+",
        "latest_repo": "Sahayak",
        "synced_ist": datetime.now(IST).strftime("%d %b, %H:%M IST"),
    }

    try:
        user = gh_get(f"https://api.github.com/users/{USERNAME}")
        metrics["repo_count"] = str(user.get("public_repos", metrics["repo_count"]))
    except Exception:
        pass

    try:
        pr_url = (
            f"https://api.github.com/search/issues"
            f"?q=author:{USERNAME}+type:pr+is:merged+-user:{USERNAME}&per_page=1"
        )
        pr_data = gh_get(pr_url)
        metrics["pr_count"] = str(pr_data.get("total_count", metrics["pr_count"]))
    except Exception:
        pass

    try:
        repos = gh_get(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed"
        )
        metrics["stars"] = str(sum(r.get("stargazers_count", 0) for r in repos))
        non_profile = [r for r in repos if r["name"].lower() != USERNAME.lower()]
        top = non_profile[0] if non_profile else (repos[0] if repos else None)
        if top:
            metrics["latest_repo"] = clip(f"{top['name']} ({time_ago(top['pushed_at'])})", 26)
    except Exception:
        pass

    return metrics


THEMES = {
    "dark": {
        "bg": "#0d1117",
        "header": "#161b22",
        "border": "#30363d",
        "divider": "#21262d",
        "text": "#e6edf3",
        "sub": "#c9d1d9",
        "muted": "#8b949e",
        "accent": "#58a6ff",
        "green": "#3fb950",
        "pill_bg": "#161b22",
    },
    "light": {
        "bg": "#ffffff",
        "header": "#f6f8fa",
        "border": "#d0d7de",
        "divider": "#eaeef2",
        "text": "#1f2328",
        "sub": "#32383f",
        "muted": "#656d76",
        "accent": "#0969da",
        "green": "#1a7f37",
        "pill_bg": "#f6f8fa",
    },
}

SVG_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="820" height="644" viewBox="0 0 820 644">
  <style>
    .sans { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }
    .mono { font-family: 'SF Mono', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
    .title { font-size: 12px; fill: __MUTED__; }
    .hero { font-size: 18px; font-weight: 700; fill: __TEXT__; }
    .role { font-size: 13px; fill: __MUTED__; }
    .sec { font-size: 11px; font-weight: 700; fill: __ACCENT__; letter-spacing: 1.4px; }
    .name { font-size: 13px; font-weight: 600; fill: __TEXT__; }
    .desc { font-size: 12.5px; fill: __SUB__; }
    .tag { font-size: 11.5px; fill: __MUTED__; }
    .live { font-size: 11px; font-weight: 700; fill: __GREEN__; letter-spacing: 0.8px; }
    .stat-k { font-size: 12px; fill: __MUTED__; }
    .stat-v { font-size: 12px; font-weight: 600; fill: __TEXT__; }

    @keyframes blink {
      0%, 49% { opacity: 1; }
      50%, 100% { opacity: 0; }
    }
    @keyframes pulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.35; }
    }
    .cursor { animation: blink 1.1s infinite; }
    .pulse { animation: pulse 2.2s ease-in-out infinite; }
  </style>

  <!-- Window Frame -->
  <rect x="0.5" y="0.5" width="819" height="643" rx="12" fill="__BG__" stroke="__BORDER__" />
  <path d="M 1 12 Q 1 1 12 1 L 808 1 Q 819 1 819 12 L 819 40 L 1 40 Z" fill="__HEADER__" />
  <line x1="1" y1="40" x2="819" y2="40" stroke="__BORDER__" />

  <!-- macOS Controls + Live Badge -->
  <circle cx="24" cy="20" r="5.5" fill="#ff5f56" />
  <circle cx="42" cy="20" r="5.5" fill="#ffbd2e" />
  <circle cx="60" cy="20" r="5.5" fill="#27c93f" />
  <text x="410" y="24" text-anchor="middle" class="mono title">pradeep@levelvoid — ~/profile</text>
  <circle cx="748" cy="20" r="3.8" fill="__GREEN__" class="pulse" />
  <text x="758" y="24" class="mono live">LIVE</text>

  <!-- Identity Header -->
  <text x="36" y="76" class="sans hero">Pradeep Biswas</text>
  <text x="784" y="75" text-anchor="end" class="mono tag">Pune, India · MIT-WPU '27</text>

  <text x="36" y="100" class="mono role">Software &amp; AI Engineer · Applied AI Research</text>
  <text x="784" y="100" text-anchor="end" class="mono live">OPEN TO 2027 ROLES</text>

  <line x1="36" y1="122" x2="784" y2="122" stroke="__DIVIDER__" />

  <!-- Section 1: Experience & Recognition -->
  <text x="36" y="150" class="mono sec">EXPERIENCE &amp; RECOGNITION</text>

  <text x="36" y="178" class="mono name">Hovera Digital</text>
  <text x="192" y="178" class="sans desc">Split Shopify AI copilot into 9 modular skills + Langfuse tracing</text>
  <text x="784" y="178" text-anchor="end" class="mono tag">SWE Intern</text>

  <text x="36" y="206" class="mono name">Infosys</text>
  <text x="192" y="206" class="sans desc">Built real-time vehicle telemetry &amp; role-based iOS backend</text>
  <text x="784" y="206" text-anchor="end" class="mono tag">iOS Intern</text>

  <text x="36" y="234" class="mono name">Google DeepMind</text>
  <text x="192" y="234" class="sans desc">Selected among Top 200 APAC attendees, Research Symposium</text>
  <text x="784" y="234" text-anchor="end" class="mono tag">Invited</text>

  <line x1="36" y1="256" x2="784" y2="256" stroke="__DIVIDER__" />

  <!-- Section 2: Open Source -->
  <text x="36" y="284" class="mono sec">UPSTREAM OPEN SOURCE</text>
  <text x="784" y="284" text-anchor="end" class="mono tag">Merged across 5 major repos</text>

  <text x="36" y="312" class="mono name">OpenTelemetry</text>
  <text x="192" y="312" class="sans desc">Extended C++ SDK process telemetry detector</text>
  <text x="784" y="312" text-anchor="end" class="mono tag">C++ · #4437</text>

  <text x="36" y="340" class="mono name">Apple Container</text>
  <text x="192" y="340" class="sans desc">Fixed container runtime filesystem mount path parsing</text>
  <text x="784" y="340" text-anchor="end" class="mono tag">Swift · #2103</text>

  <text x="36" y="368" class="mono name">Hugging Face</text>
  <text x="192" y="368" class="sans desc">Removed redundant HTTP fetches across 21 model CI suites</text>
  <text x="784" y="368" text-anchor="end" class="mono tag">Python · #47218</text>

  <text x="36" y="396" class="mono name">libp2p</text>
  <text x="192" y="396" class="sans desc">Fixed async P2P client shutdown hangs</text>
  <text x="784" y="396" text-anchor="end" class="mono tag">Python · #1594</text>

  <text x="36" y="424" class="mono name">Firefox iOS</text>
  <text x="192" y="424" class="sans desc">Shipped mobile UI layout &amp; tab-state bug fixes</text>
  <text x="784" y="424" text-anchor="end" class="mono tag">Swift · #34874</text>

  <line x1="36" y1="446" x2="784" y2="446" stroke="__DIVIDER__" />

  <!-- Section 3: Selected Builds -->
  <text x="36" y="474" class="mono sec">SELECTED BUILDS</text>

  <text x="36" y="502" class="mono name">Sahayak</text>
  <text x="192" y="502" class="sans desc">Real-time voice AI across 15 Indian languages (Gemini · AlloyDB)</text>
  <text x="784" y="502" text-anchor="end" class="mono tag">Top 15 Buildathon</text>

  <text x="36" y="530" class="mono name">Cyster</text>
  <text x="192" y="530" class="sans desc">AI wellness app serving 50+ TestFlight users (FastAPI · Vertex AI)</text>
  <text x="784" y="530" text-anchor="end" class="mono tag">iOS &amp; Android</text>

  <text x="36" y="558" class="mono name">Agent Harness</text>
  <text x="192" y="558" class="sans desc">From-scratch AI agent runtime &amp; reasoning evaluator</text>
  <text x="784" y="558" text-anchor="end" class="mono tag">AI Research</text>

  <!-- Live Telemetry Strip -->
  <rect x="36" y="580" width="748" height="30" rx="6" fill="__PILL_BG__" stroke="__DIVIDER__" />
  <text x="50" y="599" class="mono"><tspan class="stat-k">Repos </tspan><tspan class="stat-v">__REPO_COUNT__</tspan><tspan class="stat-k">   ·   Merged PRs </tspan><tspan class="stat-v">__PR_COUNT__</tspan><tspan class="stat-k">   ·   Stars </tspan><tspan class="stat-v">__STARS__</tspan><tspan class="stat-k">   ·   Latest </tspan><tspan class="stat-v">__LATEST_REPO__</tspan></text>

  <!-- Bottom Interactive Prompt -->
  <text x="36" y="631" class="mono live">$</text>
  <rect x="50" y="620" width="7.5" height="13" rx="1" fill="__GREEN__" class="cursor" />
  <text x="784" y="631" text-anchor="end" class="mono tag">Auto-synced __SYNCED_IST__</text>
</svg>
"""


def render_svg(theme: dict, metrics: dict) -> str:
    svg = SVG_TEMPLATE
    replacements = {
        "__BG__": theme["bg"],
        "__HEADER__": theme["header"],
        "__BORDER__": theme["border"],
        "__DIVIDER__": theme["divider"],
        "__TEXT__": theme["text"],
        "__SUB__": theme["sub"],
        "__MUTED__": theme["muted"],
        "__ACCENT__": theme["accent"],
        "__GREEN__": theme["green"],
        "__PILL_BG__": theme["pill_bg"],
        "__PR_COUNT__": html.escape(metrics["pr_count"]),
        "__REPO_COUNT__": html.escape(metrics["repo_count"]),
        "__STARS__": html.escape(metrics["stars"]),
        "__LATEST_REPO__": html.escape(metrics["latest_repo"]),
        "__SYNCED_IST__": html.escape(metrics["synced_ist"]),
    }
    for key, value in replacements.items():
        svg = svg.replace(key, value)
    return svg


def main():
    os.makedirs("assets", exist_ok=True)
    metrics = fetch_live_metrics()
    for mode, palette in THEMES.items():
        out_path = os.path.join("assets", f"trace-{mode}.svg")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(render_svg(palette, metrics))
    print("Generated minimal terminal SVGs:", metrics)


if __name__ == "__main__":
    main()
