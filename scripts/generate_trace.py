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
        "User-Agent": f"{USERNAME}-trace-generator",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def time_ago(iso_str: str) -> str:
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    delta = datetime.now(timezone.utc) - dt
    secs = int(delta.total_seconds())
    if secs < 3600:
        return f"{max(1, secs // 60)}m ago"
    if secs < 86400:
        return f"{secs // 3600}h ago"
    return f"{secs // 86400}d ago"


def clip(text: str, max_len: int = 44) -> str:
    return text if len(text) <= max_len else text[: max_len - 1] + "…"


def fetch_live_metrics() -> dict:
    # Safe defaults if GitHub API is temporarily unreachable
    metrics = {
        "pr_count": "8+",
        "repo_count": "20+",
        "stars": "0",
        "latest_repo": "LevelVoid (active)",
        "latest_pr": "open-telemetry/opentelemetry-cpp #4437",
        "synced_ist": datetime.now(IST).strftime("%d %b · %H:%M IST"),
    }

    try:
        pr_url = (
            f"https://api.github.com/search/issues"
            f"?q=author:{USERNAME}+type:pr+is:merged+-user:{USERNAME}"
            f"&sort=updated&order=desc&per_page=10"
        )
        pr_data = gh_get(pr_url)
        metrics["pr_count"] = str(pr_data.get("total_count", 0))
        items = pr_data.get("items", [])
        if items:
            latest = items[0]
            repo_full = latest["repository_url"].split("/repos/")[-1]
            metrics["latest_pr"] = clip(f"{repo_full} #{latest['number']}")
    except Exception:
        pass

    try:
        repos = gh_get(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed"
        )
        metrics["repo_count"] = str(len(repos))
        metrics["stars"] = str(sum(r.get("stargazers_count", 0) for r in repos))
        non_profile = [r for r in repos if r["name"].lower() != USERNAME.lower()]
        top = non_profile[0] if non_profile else (repos[0] if repos else None)
        if top:
            ago = time_ago(top["pushed_at"])
            lang = top.get("language") or "code"
            metrics["latest_repo"] = clip(f"{top['name']} [{lang}] · {ago}")
    except Exception:
        pass

    return metrics


THEMES = {
    "dark": {
        "bg": "#0d1117",
        "header": "#161b22",
        "border": "#30363d",
        "grid": "#21262d",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "blue": "#58a6ff",
        "purple": "#bc8cff",
        "green": "#3fb950",
        "amber": "#d29922",
        "cyan": "#39c5cf",
        "bar_bg": "#161b22",
    },
    "light": {
        "bg": "#ffffff",
        "header": "#f6f8fa",
        "border": "#d0d7de",
        "grid": "#eaeef2",
        "text": "#1f2328",
        "muted": "#656d76",
        "blue": "#0969da",
        "purple": "#8250df",
        "green": "#1a7f37",
        "amber": "#9a6700",
        "cyan": "#0550ae",
        "bar_bg": "#f6f8fa",
    },
}

SVG_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="860" height="528" viewBox="0 0 860 528">
  <style>
    .mono { font-family: 'SF Mono', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 12.5px; }
    .small { font-family: 'SF Mono', ui-monospace, Menlo, Consolas, monospace; font-size: 11px; }
    .title { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 12px; fill: __MUTED__; }
    .bold { font-weight: 700; }
    .val { fill: __TEXT__; }
    .muted { fill: __MUTED__; }
    .blue { fill: __BLUE__; font-weight: 600; }
    .purple { fill: __PURPLE__; font-weight: 600; }
    .green { fill: __GREEN__; font-weight: 600; }
    .amber { fill: __AMBER__; }
    .cyan { fill: __CYAN__; }

    @keyframes blink {
      0%, 49% { opacity: 1; }
      50%, 100% { opacity: 0; }
    }
    @keyframes pulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.3; }
    }
    @keyframes reveal {
      from { opacity: 0; }
      to { opacity: 1; }
    }

    .cursor { animation: blink 1.1s infinite; }
    .pulse { animation: pulse 2s ease-in-out infinite; }
    .bar { opacity: 0; animation: reveal 0.45s ease-out forwards; }
    .d1 { animation-delay: 0.05s; }
    .d2 { animation-delay: 0.15s; }
    .d3 { animation-delay: 0.25s; }
    .d4 { animation-delay: 0.35s; }
    .d5 { animation-delay: 0.45s; }
    .d6 { animation-delay: 0.55s; }
    .d7 { animation-delay: 0.65s; }
    .d8 { animation-delay: 0.75s; }
  </style>

  <!-- Window Frame -->
  <rect x="0.5" y="0.5" width="859" height="527" rx="12" fill="__BG__" stroke="__BORDER__" />
  <path d="M 1 12 Q 1 1 12 1 L 848 1 Q 859 1 859 12 L 859 36 L 1 36 Z" fill="__HEADER__" />
  <line x1="1" y1="36" x2="859" y2="36" stroke="__BORDER__" />

  <!-- Window Controls + Live Indicator -->
  <circle cx="22" cy="18" r="5.5" fill="#ff5f56" />
  <circle cx="40" cy="18" r="5.5" fill="#ffbd2e" />
  <circle cx="58" cy="18" r="5.5" fill="#27c93f" />
  <text x="430" y="22" text-anchor="middle" class="title">levelvoid — otel-trace-viewer — production</text>
  <circle cx="786" cy="18" r="4" fill="__GREEN__" class="pulse" />
  <text x="796" y="22" class="small green">LIVE</text>

  <!-- Command Prompt with Blinking Cursor -->
  <text x="24" y="62" class="mono" xml:space="preserve"><tspan class="green">$ </tspan><tspan class="val bold">levelvoid</tspan><tspan class="blue"> --trace --env=production</tspan></text>
  <rect x="305" y="50" width="7.5" height="14" rx="1" fill="__GREEN__" class="cursor" />

  <!-- Trace Metadata Header -->
  <text x="24" y="86" class="mono" xml:space="preserve"><tspan class="muted">TRACE_ID: </tspan><tspan class="val">pradeep-biswas-2027</tspan><tspan class="muted">   STATUS: </tspan><tspan class="green">OPEN_TO_ROLES</tspan><tspan class="muted">   LOC: </tspan><tspan class="val">PUNE_IN</tspan></text>
  <text x="24" y="106" class="small" xml:space="preserve"><tspan class="muted">UPSTREAM_MERGED: </tspan><tspan class="amber">__PR_COUNT__ PRs</tspan><tspan class="muted">   REPOS: </tspan><tspan class="val">__REPO_COUNT__</tspan><tspan class="muted">   STARS: </tspan><tspan class="val">__STARS__</tspan><tspan class="muted">   SYNCED: </tspan><tspan class="cyan">__SYNCED_IST__</tspan></text>
  <line x1="24" y1="118" x2="836" y2="118" stroke="__GRID__" />

  <!-- Waterfall Timeline Grid (Right Column) -->
  <rect x="668" y="126" width="168" height="384" rx="6" fill="__BAR_BG__" />
  <line x1="710" y1="126" x2="710" y2="510" stroke="__GRID__" stroke-dasharray="2,3" />
  <line x1="752" y1="126" x2="752" y2="510" stroke="__GRID__" stroke-dasharray="2,3" />
  <line x1="794" y1="126" x2="794" y2="510" stroke="__GRID__" stroke-dasharray="2,3" />

  <!-- Root Span -->
  <text x="24" y="144" class="mono" xml:space="preserve"><tspan class="purple">▼ root:</tspan><tspan class="val bold"> software_&amp;_ai_engineer </tspan><tspan class="muted">[MIT-WPU '27 · AI Research &amp; Systems]</tspan></text>
  <rect x="674" y="135" width="156" height="9" rx="3" fill="__PURPLE__" class="bar d1" />

  <!-- Span 1: Upstream Open Source -->
  <text x="24" y="170" class="mono" xml:space="preserve"><tspan class="muted">  ├─▶ </tspan><tspan class="blue">span: upstream_open_source</tspan><tspan class="muted">                </tspan><tspan class="green">[MERGED · __PR_COUNT__ PRs]</tspan></text>
  <rect x="676" y="161" width="76" height="8" rx="3" fill="__BLUE__" class="bar d2" />

  <text x="24" y="190" class="mono" xml:space="preserve"><tspan class="muted">  │    ├── </tspan><tspan class="val">opentelemetry-cpp </tspan><tspan class="cyan">(C++)  </tspan><tspan class="amber">#4437 </tspan><tspan class="muted">process_resource_detector</tspan></text>
  <rect x="678" y="182" width="32" height="6" rx="2" fill="__CYAN__" class="bar d2" />

  <text x="24" y="210" class="mono" xml:space="preserve"><tspan class="muted">  │    ├── </tspan><tspan class="val">apple/container   </tspan><tspan class="cyan">(Swift)</tspan><tspan class="amber">#2103 </tspan><tspan class="muted">tmpfsMounts()_refactor</tspan></text>
  <rect x="692" y="202" width="28" height="6" rx="2" fill="__CYAN__" class="bar d3" />

  <text x="24" y="230" class="mono" xml:space="preserve"><tspan class="muted">  │    ├── </tspan><tspan class="val">hf/transformers   </tspan><tspan class="cyan">(Py)   </tspan><tspan class="amber">#47218</tspan><tspan class="muted"> coco_ci_fixture_loading</tspan></text>
  <rect x="706" y="222" width="24" height="6" rx="2" fill="__CYAN__" class="bar d3" />

  <text x="24" y="250" class="mono" xml:space="preserve"><tspan class="muted">  │    ├── </tspan><tspan class="val">libp2p/py-libp2p  </tspan><tspan class="cyan">(Py)   </tspan><tspan class="amber">#1594 </tspan><tspan class="muted">trio_nursery_exit_fix</tspan></text>
  <rect x="718" y="242" width="22" height="6" rx="2" fill="__CYAN__" class="bar d4" />

  <text x="24" y="270" class="mono" xml:space="preserve"><tspan class="muted">  │    └── </tspan><tspan class="val">firefox-ios       </tspan><tspan class="cyan">(Swift)</tspan><tspan class="amber">#34874</tspan><tspan class="muted"> ui_&amp;_tab_state_fixes</tspan></text>
  <rect x="730" y="262" width="20" height="6" rx="2" fill="__CYAN__" class="bar d4" />

  <!-- Span 2: Research & Agentic Systems -->
  <text x="24" y="298" class="mono" xml:space="preserve"><tspan class="muted">  ├─▶ </tspan><tspan class="blue">span: research_&amp;_agentic_systems</tspan><tspan class="muted">          </tspan><tspan class="amber">[ACTIVE]</tspan></text>
  <rect x="734" y="289" width="66" height="8" rx="3" fill="__AMBER__" class="bar d5" />

  <text x="24" y="318" class="mono" xml:space="preserve"><tspan class="muted">  │    ├── </tspan><tspan class="val">agent_harness     </tspan><tspan class="muted">from-scratch ReAct runtime + CoT eval</tspan></text>
  <rect x="738" y="310" width="34" height="6" rx="2" fill="__AMBER__" class="bar d5" />

  <text x="24" y="338" class="mono" xml:space="preserve"><tspan class="muted">  │    ├── </tspan><tspan class="val">sahayak           </tspan><tspan class="muted">Gemini Live · AlloyDB ScaNN · 15 langs</tspan></text>
  <rect x="754" y="330" width="32" height="6" rx="2" fill="__AMBER__" class="bar d6" />

  <text x="24" y="358" class="mono" xml:space="preserve"><tspan class="muted">  │    └── </tspan><tspan class="val">cyster            </tspan><tspan class="muted">FastAPI Cloud Run · Vertex AI · 50+ users</tspan></text>
  <rect x="770" y="350" width="28" height="6" rx="2" fill="__AMBER__" class="bar d6" />

  <!-- Span 3: Experience & Recognition -->
  <text x="24" y="386" class="mono" xml:space="preserve"><tspan class="muted">  ├─▶ </tspan><tspan class="blue">span: experience_&amp;_recognition</tspan><tspan class="muted">            </tspan><tspan class="purple">[SHIPPED]</tspan></text>
  <rect x="764" y="377" width="58" height="8" rx="3" fill="__PURPLE__" class="bar d7" />

  <text x="24" y="406" class="mono" xml:space="preserve"><tspan class="muted">  │    ├── </tspan><tspan class="val">hovera_digital    </tspan><tspan class="muted">9-skill Shopify AI copilot + Langfuse</tspan></text>
  <rect x="768" y="398" width="26" height="6" rx="2" fill="__PURPLE__" class="bar d7" />

  <text x="24" y="426" class="mono" xml:space="preserve"><tspan class="muted">  │    ├── </tspan><tspan class="val">infosys           </tspan><tspan class="muted">real-time WebSocket SDV telemetry (iOS)</tspan></text>
  <rect x="782" y="418" width="24" height="6" rx="2" fill="__PURPLE__" class="bar d7" />

  <text x="24" y="446" class="mono" xml:space="preserve"><tspan class="muted">  │    └── </tspan><tspan class="val">google_deepmind   </tspan><tspan class="muted">Top 200 APAC Research Symposium attendee</tspan></text>
  <rect x="796" y="438" width="24" height="6" rx="2" fill="__PURPLE__" class="bar d8" />

  <!-- Span 4: Live GitHub Telemetry (Auto-updated) -->
  <text x="24" y="474" class="mono" xml:space="preserve"><tspan class="muted">  └─▶ </tspan><tspan class="green">span: live_github_telemetry</tspan><tspan class="muted">               </tspan><tspan class="green">[AUTO-SYNCED]</tspan></text>
  <rect x="802" y="465" width="28" height="8" rx="3" fill="__GREEN__" class="pulse" />

  <text x="24" y="494" class="mono" xml:space="preserve"><tspan class="muted">       ├── </tspan><tspan class="val">latest_push       </tspan><tspan class="cyan">__LATEST_REPO__</tspan></text>
  <text x="24" y="512" class="mono" xml:space="preserve"><tspan class="muted">       └── </tspan><tspan class="val">latest_merged_pr  </tspan><tspan class="amber">__LATEST_PR__</tspan></text>
</svg>
"""


def render_svg(theme: dict, metrics: dict) -> str:
    svg = SVG_TEMPLATE
    replacements = {
        "__BG__": theme["bg"],
        "__HEADER__": theme["header"],
        "__BORDER__": theme["border"],
        "__GRID__": theme["grid"],
        "__TEXT__": theme["text"],
        "__MUTED__": theme["muted"],
        "__BLUE__": theme["blue"],
        "__PURPLE__": theme["purple"],
        "__GREEN__": theme["green"],
        "__AMBER__": theme["amber"],
        "__CYAN__": theme["cyan"],
        "__BAR_BG__": theme["bar_bg"],
        "__PR_COUNT__": html.escape(metrics["pr_count"]),
        "__REPO_COUNT__": html.escape(metrics["repo_count"]),
        "__STARS__": html.escape(metrics["stars"]),
        "__SYNCED_IST__": html.escape(metrics["synced_ist"]),
        "__LATEST_REPO__": html.escape(metrics["latest_repo"]),
        "__LATEST_PR__": html.escape(metrics["latest_pr"]),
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
    print("Generated trace SVGs with metrics:", metrics)


if __name__ == "__main__":
    main()
