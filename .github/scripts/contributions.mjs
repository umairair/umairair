// Draws the last year of contributions as 3D bars, in GitHub's own greens,
// light and dark. Run daily by .github/workflows/contributions.yml.
import { writeFileSync, mkdirSync, readFileSync } from "node:fs";

const user = process.env.GH_USER;
const token = process.env.GITHUB_TOKEN;
const OUT = "assets";

const THEMES = {
  light: { text: "#1f2328", mute: "#59636e", levels: ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"] },
  dark: { text: "#f0f6fc", mute: "#9198a1", levels: ["#21262d", "#0e4429", "#006d32", "#26a641", "#39d353"] },
};

async function fetchCalendar() {
  const query = `query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}`;
  const res = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: { Authorization: `bearer ${token}`, "Content-Type": "application/json" },
    body: JSON.stringify({ query, variables: { login: user } }),
  });
  const json = await res.json();
  if (!res.ok || json.errors) throw new Error(JSON.stringify(json.errors ?? json));
  return json.data.user.contributionsCollection.contributionCalendar;
}

function shade(hex, f) {
  const n = parseInt(hex.slice(1), 16);
  const c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.round(v * f));
  return "#" + c.map((v) => v.toString(16).padStart(2, "0")).join("");
}

function stats(days) {
  let longest = 0, run = 0, active = 0;
  for (const d of days) {
    if (d.contributionCount > 0) { run++; active++; longest = Math.max(longest, run); } else run = 0;
  }
  // today may not have a commit yet, so the current streak can end yesterday
  let current = 0, i = days.length - 1;
  if (days[i]?.contributionCount === 0) i--;
  for (; i >= 0 && days[i].contributionCount > 0; i--) current++;
  return { longest, current, active, total: days.length };
}

export function render(cal, theme) {
  const t = THEMES[theme];
  const days = cal.weeks.flatMap((w) => w.contributionDays);
  // One huge day would flatten everything else, so heights and shades are
  // set against the busiest ordinary day (the 95th percentile), and the
  // greens split this year's active days into four even groups, by count.
  const counts = days.map((d) => d.contributionCount).filter((n) => n > 0).sort((a, b) => a - b);
  const at = (q) => counts[Math.min(counts.length - 1, Math.floor(q * counts.length))] ?? 1;
  const cap = Math.max(1, at(0.95));
  const cuts = [at(0.25), at(0.5), at(0.75)];
  const level = (n) => (n === 0 ? 0 : 1 + cuts.filter((c) => n > c).length);
  // a cell's top face is spanned by one week (Wx, Wy) and one day (Dx, Dy)
  const Wx = 14.2, Wy = 3.2, Dx = -6.6, Dy = 5.2, H = 72, top = 84;
  const weeks = cal.weeks.length;
  const ox = 7 * -Dx + 2;
  const bars = [];
  cal.weeks.forEach((w, wi) => w.contributionDays.forEach((d) => {
    const di = new Date(d.date + "T00:00:00Z").getUTCDay();
    const n = d.contributionCount;
    const h = n ? 4 + (H - 4) * Math.min(1, Math.log1p(n) / Math.log1p(cap)) : 1.5;
    bars.push({ wi, di, h, c: t.levels[level(n)] });
  }));
  // paint back to front
  bars.sort((a, b) => (a.wi + a.di) - (b.wi + b.di) || a.di - b.di);
  const poly = (pts, fill) => `<polygon points="${pts.map((p) => p.map((v) => v.toFixed(1)).join(",")).join(" ")}" fill="${fill}"/>`;
  let g = "";
  for (const { wi, di, h, c } of bars) {
    // each cell sits inside its slot with a small gap, like GitHub's squares
    const k = 0.84, m = (1 - k) / 2;
    const x = ox + (wi + m) * Wx + (di + m) * Dx, y = top + H + (wi + m) * Wy + (di + m) * Dy;
    const A = [x, y], B = [x + k * Wx, y + k * Wy], C = [x + k * (Wx + Dx), y + k * (Wy + Dy)], E = [x + k * Dx, y + k * Dy];
    const up = ([px, py]) => [px, py - h];
    g += poly([up(E), up(C), C, E], shade(c, 0.78));
    g += poly([up(B), up(C), C, B], shade(c, 0.62));
    g += poly([up(A), up(B), up(C), up(E)], c);
  }
  const st = stats(days);
  const W = Math.ceil(ox + weeks * Wx + 2), Ht = Math.ceil(top + H + weeks * Wy + 7 * Dy + 4);
  // Fira Sans, the README's typeface, embedded so the graphic matches it everywhere (OFL, fonts/OFL.txt)
  const here = new URL(".", import.meta.url).pathname;
  const face = (w, file) => `@font-face{font-family:Fira;font-weight:${w};src:url(data:font/ttf;base64,${readFileSync(here + "fonts/" + file, "utf8").trim()}) format("truetype")}`;
  const font = "Fira,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif";
  const fmt = (n) => n.toLocaleString("en-US");
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${Ht}" viewBox="0 0 ${W} ${Ht}" font-family="${font}">
<style>${face(400, "fira-Regular.b64")}${face(600, "fira-SemiBold.b64")}</style>
<text x="0" y="24" font-size="24" font-weight="600" fill="${t.text}">${fmt(cal.totalContributions)} contributions in the last year</text>
<text x="0" y="56" font-size="19" fill="${t.mute}">Days with contributions: ${st.active} · Longest streak: ${st.longest} days · Current streak: ${st.current} days</text>
${g}
</svg>
`;
}

if (process.argv[2] === "--sample") {
  const cal = JSON.parse(readFileSync(process.argv[3], "utf8"));
  mkdirSync(OUT, { recursive: true });
  for (const th of Object.keys(THEMES)) writeFileSync(`${OUT}/contributions-${th}.svg`, render(cal, th));
} else if (import.meta.url === `file://${process.argv[1]}`) {
  const cal = await fetchCalendar();
  mkdirSync(OUT, { recursive: true });
  for (const th of Object.keys(THEMES)) writeFileSync(`${OUT}/contributions-${th}.svg`, render(cal, th));
  describe(cal);
}

// Put the same numbers into the README as text, for screen readers and AI agents:
// the graphic's alt text, and the line between the stats markers in the text version.
function describe(cal) {
  const st = stats(cal.weeks.flatMap((w) => w.contributionDays));
  const line = `${cal.totalContributions.toLocaleString("en-US")} contributions in the last year. Days with contributions: ${st.active}. Longest streak: ${st.longest} days. Current streak: ${st.current} days.`;
  let md = readFileSync("README.md", "utf8");
  md = md.replace(/(contributions-light-[^"]*\.svg" width="100%" alt=")[^"]*"/, `$1${line}"`);
  md = md.replace(/(<!-- stats -->)[\s\S]*?(<!-- \/stats -->)/, `$1${line}$2`);
  writeFileSync("README.md", md);
}
