"""Update just the language and calendar panels from GitHub's public data."""
from collections import Counter
from datetime import date, timedelta
import json
import os
from urllib.request import Request, urlopen

from build_profile import (
    P, ACCENT, BRIGHT, HIGHLIGHT, EDGE, MUTED, TRACK, TEXT,
    svg, text, rect, path, circle, panel,
)

QUERY = """
query Profile($user: String!, $after: String) {
  user(login: $user) {
    repositories(first: 100, after: $after, privacy: PUBLIC, isFork: false,
                 ownerAffiliations: [OWNER]) {
      nodes { primaryLanguage { name } }
      pageInfo { hasNextPage endCursor }
    }
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def get_stats():
    languages = Counter()
    cursor = None
    while True:
        payload = {"query": QUERY, "variables": {"user": P["username"], "after": cursor}}
        request = Request("https://api.github.com/graphql", json.dumps(payload).encode(),
                          headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                                   "Content-Type": "application/json"})
        with urlopen(request, timeout=30) as body:
            result = json.load(body)
        if result.get("errors") or not result.get("data", {}).get("user"):
            raise RuntimeError("GitHub did not return a complete public profile.")
        user = result["data"]["user"]
        repos = user["repositories"]
        languages.update(r["primaryLanguage"]["name"] for r in repos["nodes"] if r["primaryLanguage"])
        if not repos["pageInfo"]["hasNextPage"]:
            break
        cursor = repos["pageInfo"]["endCursor"]
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = {date.fromisoformat(d["date"]): d["contributionCount"]
            for week in weeks for d in week["contributionDays"]}
    return languages, days


def language_chart(counts, mobile, suffix):
    # Count each public, non-fork repository with an identified language once.
    rows = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    total, distinct = sum(counts.values()), len(rows)
    if distinct > 8:
        rows = rows[:7] + [("Other", sum(n for _, n in rows[7:]))]
    # As in Wired, language swatches are keyed to languages, not chart position.
    colors = {"JavaScript": "#f1e05a", "HTML": "#e34c26", "TypeScript": "#3178c6",
              "CSS": "#9162d9", "Java": "#b07219", "Python": "#3572a5", "C++": "#f34b7d"}
    h = (260 if mobile else 125) + max(6, len(rows)) * 35
    w = 580 if mobile else 1000
    b = panel(w, h, "Language matrix", f"{total} REPOS" if mobile else "PRIMARY LANGUAGE  /  PUBLIC REPOS")
    cx, cy, radius = (458, 157, 57) if mobile else (816, h//2, 78)
    if mobile:
        b += text(28, 111, "PRIMARY LANGUAGE", 18, HIGHLIGHT, True, spacing=1)
        b += text(28, 149, "Public repositories", 18, MUTED)
        b += text(28, 177, "Forks excluded", 18, MUTED)
    b += circle(cx, cy, radius, "none", f'stroke="{TRACK}" stroke-width="16"')
    offset = 0
    for i, (name, count) in enumerate(rows):
        color, percent = colors.get(name, HIGHLIGHT), count*100/total
        y = (263 if mobile else 103) + 35*i
        bar_x, segments = (205, 15) if mobile else (211, 23)
        b += circle(34, y-6, 6, color)
        b += text(54, y, name if len(name)<=13 else name[:12]+"…", 18, BRIGHT, True)
        # Segment lengths and the ring both represent shares out of 100%.
        length = percent * segments/100
        for k in range(segments):
            x = bar_x+15*k
            b += rect(x, y-14, 12, 14, TRACK)
            if length > k:
                b += rect(x, y-14, round(12*min(1, length-k), 2), 14, color)
        b += text(w-27 if mobile else 660, y, f"{percent:.1f}%", 18, TEXT, True, "end")
        arc = max(percent-.45, percent*.90)
        attrs = (f'pathLength="100" stroke="{color}" stroke-width="16" '
                 f'stroke-dasharray="{arc:.4f} {100-arc:.4f}" stroke-dashoffset="{-offset:.4f}" '
                 f'transform="rotate(-90 {cx} {cy})"')
        b += circle(cx, cy, radius, "none", attrs)
        offset += percent
    b += text(cx, cy+1, distinct, 32, BRIGHT, True, "middle")
    b += text(cx, cy+24, "LANGS", 14, HIGHLIGHT, True, "middle", 1)
    if not mobile:
        b += text(cx, h-34, f"{total} REPOS  /  FORKS EXCLUDED", 15, MUTED, anchor="middle")
    svg("languages"+suffix, w, h, b, f"Primary languages in {total} public non-fork repositories")


def activity(days, mobile, suffix):
    # Use exactly 52 seven-day buckets. Exclude padding cells in the GitHub calendar.
    end = max(days)
    dates = [end-timedelta(days=n) for n in reversed(range(364))]
    values = [days[d] for d in dates]
    weeks = [sum(values[i:i+7]) for i in range(0, 364, 7)]
    weekdays = [sum(days[d] for d in dates if d.weekday()==n) for n in range(7)]
    run = best = 0
    for count in values:
        run = run+1 if count else 0
        best = max(best, run)
    stats = [("CONTRIBUTIONS", sum(values)), ("ACTIVE DAYS", sum(n>0 for n in values)),
             ("BEST STREAK", f"{best}d"), ("PEAK DAY", max(values))]
    w, h = (580, 512) if mobile else (1000, 309)
    b = panel(w, h, "Signal telemetry", "52 WEEKS" if mobile else "52 WEEKS  /  THROUGH "+end.isoformat())
    cw = 253 if mobile else 159
    for i, (label, value) in enumerate(stats):
        x, y = 28+(cw+14)*(i%2), 83+101*(i//2)
        b += rect(x, y, cw, 86, TRACK, f'rx="4" fill-opacity=".55" stroke="{EDGE}" stroke-opacity=".45"')
        b += text(x+14, y+27, label, 16 if mobile else 14, MUTED, True)
        b += text(x+14, y+67, value, 32, (ACCENT, HIGHLIGHT, BRIGHT, ACCENT)[i], True)
    x, y, width = (28, 438, 212) if mobile else (393, 246, 245)
    b += text(x, y-133, "BY WEEKDAY", 16, HIGHLIGHT, True, spacing=1)
    for i, count in enumerate(weekdays):
        bx = x+round(i*width/7)
        bar = round(count*91/(max(weekdays) or 1))
        b += rect(bx, y-94, 21, 94, TRACK, 'opacity=".45"')
        peak = count == max(weekdays)
        b += rect(bx, y-bar, 21, bar, ACCENT if peak else HIGHLIGHT,
                  'filter="url(#glow)"' if peak else 'fill-opacity=".55"')
        b += text(bx+10, y-bar-8, count, 13, BRIGHT, anchor="middle")
        b += text(bx+10, y+21, "MTWTFSS"[i], 15, MUTED, anchor="middle")
    x, width = (264, 288) if mobile else (674, 294)
    b += text(x, y-133, "WEEKLY ACTIVITY", 16, HIGHLIGHT, True, spacing=1)
    for j in range(5):
        b += path(f"M{x} {y-25*j}h{width}", EDGE, attrs='stroke-dasharray="3 6" opacity=".72"')
    points = [(round(x+width*i/51, 1), round(y-108*count/(max(weeks) or 1), 1)) for i,count in enumerate(weeks)]
    d = "M" + "L".join(f"{px} {py}" for px,py in points)
    b += path(d+f"V{y}H{x}Z", 'none', 0, "url(#waveFill)")
    b += path(d, ACCENT, 2.6, attrs='stroke-linejoin="round" filter="url(#glow)"')
    b += circle(*points[weeks.index(max(weeks))], 4, HIGHLIGHT, 'class="pulse"')
    b += text(x, y+21, "52W AGO", 14, MUTED) + text(w-28, y+21, "NOW", 14, MUTED, anchor="end")
    if mobile:
        b += text(28, h-16, "THROUGH "+end.isoformat(), 16, MUTED)
    wave = (f'<linearGradient id="waveFill" x2="0" y2="1"><stop stop-color="{ACCENT}" stop-opacity=".40"/>'
            f'<stop offset="1" stop-color="{ACCENT}" stop-opacity=".02"/></linearGradient>')
    svg("telemetry"+suffix, w, h, b, f"52 weeks through {end}. {sum(values)} contributions. Best streak {best} days.", defs=wave)


def render(languages, days):
    if not languages or len(days)<364:
        raise ValueError("Incomplete GitHub results. Keep the last valid panels.")
    for mobile, suffix in ((False, ""), (True, "-mobile")):
        activity(days, mobile, suffix)
        language_chart(languages, mobile, suffix)


if __name__ == "__main__":
    render(*get_stats())
