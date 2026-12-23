"""The BazaarKart team: fictional, illustrated characters used in story and MCQ slides."""
CAST = {
    "Meera":   ("Lead data engineer",   "#7a4bc2", dict(skin="#c98d5e", hair="#2a1a14", style="bun", top="#7a4bc2", glasses=True)),
    "Kabir":   ("Junior data engineer", "#2f6fb5", dict(skin="#d9a273", hair="#1d1512", style="messy", top="#2f6fb5", hoodie=True)),
    "Farah":   ("Finance analyst",      "#1f8a5b", dict(skin="#e0b088", hair="#3a2018", style="long", top="#1f8a5b", collar=True)),
    "Arjun":   ("Marketing manager",    "#c2652a", dict(skin="#b97b4e", hair="#15100e", style="side", top="#e08a3c", collar=True)),
    "Dev":     ("App developer",        "#0f8a96", dict(skin="#a86c42", hair="#120d0b", style="curly", top="#159aa6", phones=True)),
    "Nandini": ("Data scientist",       "#c8386f", dict(skin="#8d5a3a", hair="#120c0a", style="bob", top="#d4487f", bindi=True)),
    "Joseph":  ("Warehouse manager",    "#a07c12", dict(skin="#7c4c2f", hair="#4a4542", style="cap", top="#e3b62f", beard=True)),
}

def avatar(name):
    _, col, a = CAST[name]
    sk, hr, st = a["skin"], a["hair"], a["style"]
    back = front = ""
    if st == "long":
        back = f'<path d="M26 46c0-20 10-30 24-30s24 10 24 30v30H26z" fill="{hr}"/>'
        front = f'<path d="M31 45c0-15 8-22 19-22s19 7 19 22c-6-3-10-8-12-13-6 8-16 12-26 13z" fill="{hr}"/>'
    elif st == "bob":
        back = f'<path d="M27 48c0-22 9-31 23-31s23 9 23 31c0 8-2 14-5 17H32c-3-3-5-9-5-17z" fill="{hr}"/>'
        front = f'<path d="M31 46c-1-15 7-23 19-23s20 8 19 23c-3-8-6-11-9-12-8 1-20 1-22-1-3 3-5 7-7 13z" fill="{hr}"/>'
    elif st == "bun":
        back = f'<circle cx="50" cy="14" r="9" fill="{hr}"/><path d="M29 46c0-20 9-29 21-29s21 9 21 29v6H29z" fill="{hr}"/>'
        front = f'<path d="M31 44c0-14 8-21 19-21s19 7 19 21c-4-9-11-13-19-13s-15 4-19 13z" fill="{hr}"/>'
    elif st == "messy":
        front = f'<path d="M30 45c-3-12 1-21 7-23l1-5 6 3 5-5 5 4 7-2 1 6c7 3 10 12 8 22-3-6-5-9-8-11-8 2-18 1-24-1-3 3-6 6-8 12z" fill="{hr}"/>'
    elif st == "side":
        front = f'<path d="M30 45c-2-16 6-26 21-26 14 0 21 10 19 26-2-5-4-8-6-10-9 1-19-1-25-6-3 4-7 9-9 16z" fill="{hr}"/>'
    elif st == "curly":
        front = "".join(f'<circle cx="{x}" cy="{y}" r="7.5" fill="{hr}"/>' for x, y in ((32, 35), (35, 26), (43, 21), (52, 20), (61, 23), (67, 30), (69, 37)))
    elif st == "cap":
        front = f'<path d="M30 40c0-14 8-22 20-22s20 8 20 22z" fill="{a["top"]}"/><path d="M28 38h48c2 0 3 4 0 5-16 2-32 2-48 0z" fill="#b98f16"/>'
    beard = f'<path d="M32 50c1 16 9 22 18 22s17-6 18-22c-3 5-6 7-9 7-5-3-13-3-18 0-3 0-6-2-9-7z" fill="{hr}"/>' if a.get("beard") else ""
    glasses = '<g fill="none" stroke="#2b2b3a" stroke-width="2"><circle cx="42" cy="47" r="6.5"/><circle cx="58" cy="47" r="6.5"/><path d="M48.500 47h3"/></g>' if a.get("glasses") else ""
    bindi = '<circle cx="50" cy="38" r="1.600" fill="#c8383e"/>' if a.get("bindi") else ""
    phones = '<path d="M29 48c0-32 42-32 42 0" fill="none" stroke="#334" stroke-width="4"/><rect x="25" y="44" width="8" height="14" rx="4" fill="#334"/><rect x="67" y="44" width="8" height="14" rx="4" fill="#334"/>' if a.get("phones") else ""
    collar = '<path d="M41 74l9 10 9-10 4 4-9 13h-8l-9-13z" fill="#fff"/>' if a.get("collar") else ""
    hood = '<path d="M36 76c4 9 24 9 28 0l4 4c-6 13-30 13-36 0z" fill="#1f4f86"/>' if a.get("hoodie") else ""
    return (f'<svg class="av" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="50" fill="{col}" opacity=".18"/>'
            f'<clipPath id="av"><circle cx="50" cy="50" r="50"/></clipPath><g clip-path="url(#av)">{back}'
            f'<path d="M14 104c0-20 15-29 36-29s36 9 36 29z" fill="{a["top"]}"/><path d="M42 62h16v14c-3 6-13 6-16 0z" fill="{sk}"/>{hood}{collar}'
            f'<ellipse cx="50" cy="47" rx="19" ry="22" fill="{sk}"/><circle cx="31" cy="49" r="4" fill="{sk}"/><circle cx="69" cy="49" r="4" fill="{sk}"/>{beard}'
            f'<circle cx="42" cy="47" r="2.400" fill="#221815"/><circle cx="58" cy="47" r="2.400" fill="#221815"/>'
            f'<path d="M38 41q4-3 8 0M54 41q4-3 8 0" stroke="{hr}" stroke-width="1.800" fill="none" stroke-linecap="round"/>'
            f'<path d="M44 58q6 5 12 0" stroke="{"#f1d5c4" if a.get("beard") else "#7b3428"}" stroke-width="2.200" fill="none" stroke-linecap="round"/>{bindi}{glasses}{front}{phones}</g></svg>')
