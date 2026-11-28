import base64, io, html
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/"
F = {w: FontProperties(fname=FD + f"FiraSans-{w}.ttf") for w in ["Regular", "Medium", "SemiBold"]}
OUT = "assets/"  # run from the repo root
W = 880
THEME = {
  "dark":  dict(fg="#f0f6fc", mute="#9198a1", link="#4493f8", garnet="#e0556b"),
  "light": dict(fg="#1f2328", mute="#59636e", link="#0969da", garnet="#8f001a"),
}

def path_d(s, weight, size, x, y):
    tp = TextPath((0, 0), s, size=size, prop=F[weight])
    d = []
    for verts, code in tp.iter_segments():
        pts = [(x + verts[i], y - verts[i + 1]) for i in range(0, len(verts), 2)]
        if code == 1: d.append("M%.2f %.2f" % pts[0])
        elif code == 2: d.append("L%.2f %.2f" % pts[0])
        elif code == 3: d.append("Q%.2f %.2f %.2f %.2f" % (*pts[0], *pts[1]))
        elif code == 4: d.append("C%.2f %.2f %.2f %.2f %.2f %.2f" % (*pts[0], *pts[1], *pts[2]))
        elif code == 79: d.append("Z")
    return " ".join(d)

def width(s, weight, size):
    if not s: return 0
    return TextPath((0, 0), s + "|", size=size, prop=F[weight]).get_extents().x1 - TextPath((0, 0), "|", size=size, prop=F[weight]).get_extents().x1

def wrap(s, weight, size, maxw):
    lines, cur = [], ""
    for w_ in s.split():
        t = (cur + " " + w_).strip()
        if width(t, weight, size) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

_emoji = {}
def emoji(ch, px):
    if ch not in _emoji:
        f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
        im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox()); b = io.BytesIO(); im.resize((96, round(96 * im.height / im.width)), Image.LANCZOS).save(b, "PNG")
        _emoji[ch] = (base64.b64encode(b.getvalue()).decode(), im.height / im.width)
    data, r = _emoji[ch]
    return data, px, px * r

class Doc:
    def __init__(s): s.items = []; s.y = 0
    def text(s, str_, weight, size, color, x=0, maxw=W, lh=1.5, gap_before=0):
        s.y += gap_before
        lines = wrap(str_, weight, size, maxw - x)
        for ln in lines:
            s.y += size * lh
            s.items.append(("t", ln, weight, size, color, x, s.y - size * (lh - 1) / 2 - size * 0.22))
        return lines
    def svg(s, t, alt, pad=2, w=W):
        h = s.y + pad
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}" role="img"><title>{html.escape(alt)}</title>']
        for it in s.items:
            if it[0] == "t":
                _, ln, wgt, size, color, x, base = it
                out.append(f'<path fill="{t[color]}" d="{path_d(ln, wgt, size, x, base)}"/>')
            elif it[0] == "img":
                _, data, x, y, w, h_ = it
                out.append(f'<image href="data:image/png;base64,{data}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h_:.1f}"/>')
            elif it[0] == "pill":
                _, x, y, w, h_, label, size = it
                out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h_:.1f}" rx="{h_/2:.1f}" fill="#8f001a"/>')
                out.append(f'<path fill="#ffffff" d="{path_d(label, "SemiBold", size, x + h_*0.55, y + h_/2 + size*0.35)}"/>')
            elif it[0] == "dot":
                _, x, y, r, color = it
                out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{t[color]}"/>')
        out.append("</svg>")
        return "\n".join(out)

def build(name, fn, alt, w=W):
    for mode, t in THEME.items():
        d = Doc(); fn(d)
        open(OUT + f"{name}-{mode}.svg", "w").write(d.svg(t, alt, w=w))

# The intro is three images so the uOttawa line can carry its own link.
def intro_name(d):
    d.text("Hi, I'm Umair", "SemiBold", 36, "fg", lh=1.3)
    data, w, h = emoji("👋", 36)
    d.items.append(("img", data, width("Hi, I'm Umair", "SemiBold", 36) + 12, d.y - h - 4, w, h))

def intro_about(d):
    d.text("I'm interested in software engineering, data, AI and cybersecurity. I love building things, and I use GitHub a lot.", "Regular", 22, "fg", gap_before=6)

SCHOOL_LEAD = "Computer Science student at "

def intro_school(d):
    size, lh = 22, 1.5
    d.y += 14 + size * lh  # a little room between the two parts of the intro
    base = d.y - size * (lh - 1) / 2 - size * 0.22
    d.items.append(("t", SCHOOL_LEAD, "Regular", size, "fg", 0, base))
    d.items.append(("t", "uOttawa", "SemiBold", size, "garnet", width(SCHOOL_LEAD, "Regular", size), base))

def intro_rest(d):
    d.text("Data Engineer Intern at PSPC, Government of Canada", "Regular", 22, "fg", lh=1.5)
    d.text("Previously Cybersecurity Assessor Intern at PSPC", "Regular", 22, "fg", lh=1.5)

def resume(d):
    data, w, h = emoji("📄", 22)
    d.text("View my résumé", "Medium", 22, "link", x=32, lh=1.4)
    d.items.append(("img", data, 0, d.y - h - 3, w, h))

def section(d):
    d.text("Some of my favourite projects:", "SemiBold", 30, "fg", lh=1.3)

def project(title, bullets):
    def f(d):
        d.text(title, "SemiBold", 26, "link", lh=1.3)
        d.y += 6
        for b in bullets:
            start = d.y
            lines = d.text(b, "Regular", 19, "fg", x=26, lh=1.5)
            d.items.append(("dot", 9, start + 19 * 1.5 / 2 + 1, 3.2, "fg"))
    return f

PROJECTS = {
 "gmi": ("Generalized Minecraft Intelligence", [
   "Model-agnostic embodied AI that turns frontier models into autonomous Minecraft players",
   "Closed-loop perception and control, LLM reasoning, hierarchical planning and persistent memory",
   "Continual adaptation and multi-agent orchestration, running against a real Minecraft server"]),
 "sloverb": ("sloverb.app", [
   "The first thing I ever shipped, built because I love slowed + reverb versions of my fav songs",
   "Launched in Feb 2025, promoted on a subreddit, and reached 10,000+ uses in a month",
   "All audio is processed in real time in the browser with the Web Audio API and WebAssembly"]),
 "eyedecide": ("EyeDecide", [
   "My first hackathon win, built solo in 36 hours at cuHacking 6 against 350+ participants",
   "Took 3rd for Best Overall Project and the Wolfram Award",
   "Real-time computer vision on a webcam, with gaze fusion and a classifier that learns during play"]),
}

if __name__ == "__main__":
    build("t-name", intro_name, "Hi, I'm Umair")
    build("t-about", intro_about, "I'm interested in software engineering, data, AI and cybersecurity. I love building things, and I use GitHub a lot.")
    # only as wide as its words, so just the words are the link (README: width = this / 880)
    build("t-school2", intro_school, "Computer Science student at uOttawa",
          w=width(SCHOOL_LEAD, "Regular", 22) + width("uOttawa", "SemiBold", 22) + 2)
    build("t-roles2", intro_rest, "Data Engineer Intern at PSPC, Government of Canada. Previously Cybersecurity Assessor Intern at PSPC.")
    build("t-resume", resume, "View my résumé")
    build("t-projects", section, "Some of my favourite projects:")
    for k, (title, bullets) in PROJECTS.items():
        build(f"t-{k}", project(title, bullets), title + ". " + " ".join(b + "." for b in bullets))
    print("ok")
