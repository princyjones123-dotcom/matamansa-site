#!/usr/bin/env python3
"""Gera as versões em outros idiomas do site da Mata Mansa.

Fonte única: index.html (português). Traduções: _i18n/en.json, es.json, fr.json
(chave = texto em português, valor = tradução; {var} são valores que o site preenche).

Uso, depois de qualquer mudança no index.html ou nas traduções:
    python3 _build/build.py          # gera en/index.html, es/index.html, fr/index.html
    python3 _build/build.py --check  # só lista textos sem tradução
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = {"en": "en", "es": "es", "fr": "fr"}
SITE = "https://matamansa.com.br"
ATTRS = ("alt", "aria-label", "placeholder", "title")
SKIP_KEY = re.compile(r"[\d\s·×+−—,.:%/()R$≈²-]*|PT|EN|ES|FR|Pix|WhatsApp.*\d{4}|@matamansa\.itacare|Mata Mansa|Itacaré|Check-in|Check-out|Pets?|≈ \d+ m²")

norm = lambda x: re.sub(r"\s+", " ", html.unescape(x)).strip()


def split_page(src):
    """Devolve (antes do corpo, corpo estático, script principal e o resto)."""
    i = src.index('<header class="top"')
    j = src.index("<script>\n{")
    return src[:i], src[i:j], src[j:]


def static_keys(body):
    keys, skip = [], 0
    for tok in re.split(r"(<[^>]+>)", body):
        if tok.startswith("<"):
            m = re.match(r"<(/?)(\w+)", tok)
            if m and m.group(2) in ("style", "script", "svg"):
                skip += -1 if m.group(1) else (0 if tok.endswith("/>") else 1)
            for a, v in re.findall(r'\s(%s)="([^"]*)"' % "|".join(ATTRS), tok):
                keys.append(norm(v))
        elif not skip:
            keys.append(norm(tok))
    return [k for k in keys if k and not SKIP_KEY.fullmatch(k)]


def script_keys(js):
    ks = [json.loads('"' + m.group(1) + '"') for m in re.finditer(r'\bt\("((?:[^"\\]|\\.)*)"', js)]
    ks += re.findall(r'cap:"([^"]+)"', js)
    am = js[js.index("const AM=["):js.index('$("#amen")')]
    for a, b in re.findall(r'\["([^"]+)","([^"]+)",', am): ks += [a, b]
    ro = js[js.index("const RO=["):js.index("RO.forEach")]
    for a, b in re.findall(r'\{n:"([^"]+)",s:"([^"]+)"', ro): ks += [a, b]
    for name in ("const QU=[", "const FQ=["):
        blk = js[js.index(name):js.index("];", js.index(name))]
        for a, b in re.findall(r'\["([^"]+)","([^"]+)"', blk): ks += [a, b]
    ks += ["Fim de semana", "Dia de semana", "Feriado", "Data especial", "Temporada", "Réveillon", "Carnaval"]
    return [k for k in ks if k != "texto em português com {var}"]


def translate_static(body, T):
    out, skip = [], 0
    for tok in re.split(r"(<[^>]+>)", body):
        if tok.startswith("<"):
            m = re.match(r"<(/?)(\w+)", tok)
            if m and m.group(2) in ("style", "script", "svg"):
                skip += -1 if m.group(1) else (0 if tok.endswith("/>") else 1)
            def attr(mm):
                k = norm(mm.group(2))
                return f' {mm.group(1)}="{html.escape(T[k], quote=True)}"' if k in T and isinstance(T[k], str) else mm.group(0)
            out.append(re.sub(r'\s(%s)="([^"]*)"' % "|".join(ATTRS), attr, tok))
        elif not skip and norm(tok) in T and isinstance(T[norm(tok)], str):
            lead, trail = re.match(r"^\s*", tok).group(0), re.search(r"\s*$", tok).group(0)
            out.append(lead + html.escape(T[norm(tok)], quote=False) + trail)
        else:
            out.append(tok)
    return "".join(out)


def build(lang, src, T):
    head, body, rest = split_page(src)
    url = f"{SITE}/{lang}/"
    head = head.replace('<html lang="pt-BR">', f'<html lang="{LANGS[lang]}">', 1)
    head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(T['__title'])}</title>", head, count=1)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(T["__desc"], quote=True)}">', head, count=1)
    head = head.replace(f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{url}">', 1)
    body = translate_static(body, T)
    data = json.dumps({lang: T}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    boot = f'<script>window.MM_LANG="{lang}";window.MM_I18N={data};</script>\n'
    return head + body + boot + rest


def main():
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    _, body, js = split_page(src)
    keys = list(dict.fromkeys(static_keys(body) + script_keys(js)))
    missing_any = False
    for lang in LANGS:
        T = json.load(open(os.path.join(ROOT, "_i18n", f"{lang}.json"), encoding="utf-8"))
        miss = [k for k in keys if k not in T]
        extra = [k for k in T if not k.startswith("__") and k not in keys]
        if miss:
            missing_any = True
            print(f"[{lang}] sem tradução ({len(miss)}):", *("   " + m for m in miss), sep="\n")
        if extra:
            print(f"[{lang}] traduções que não são mais usadas ({len(extra)}):", *("   " + e[:90] for e in extra), sep="\n")
        if "--check" in sys.argv:
            continue
        os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
        with open(os.path.join(ROOT, lang, "index.html"), "w", encoding="utf-8") as f:
            f.write(build(lang, src, T))
        print(f"{lang}/index.html gerado")
    print(f"{len(keys)} textos conferidos")
    sys.exit(1 if missing_any else 0)


if __name__ == "__main__":
    main()
