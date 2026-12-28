#!/usr/bin/env python3
"""Build bai_67/index.html from sentences JSON + translations + fragments."""
import json, re, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
TPL = '/home/kronosss2002/Desktop/AIBook/japanese_vlog_guam/bai_17/index.html'

from fugashi import Tagger
from pykakasi import kakasi

tagger = Tagger()
kks = kakasi()

KANJI_OVERRIDE = {'私': 'わたし'}  # Unidic reading わたくし -> teach わたし

def kata2hira(s):
    return ''.join(chr(ord(c) - 0x60) if '\u30a1' <= c <= '\u30f6' else c for c in s)

def hb(s):
    return ''.join(t['hepburn'] for t in kks.convert(s))

def split_runs(s):
    return re.findall(r'[\u4e00-\u9fff々]+|[^\u4e00-\u9fff々]+', s)

def has_kanji(s):
    return re.search(r'[\u4e00-\u9fff]', s) is not None

def ruby_word(surf, hira):
    """Wrap kanji runs in <ruby>, keep okurigana outside. Return None on failure."""
    if not hira or not has_kanji(surf):
        return surf
    rs = split_runs(surf)
    out, pos, i = [], 0, 0
    # leading kana runs
    while i < len(rs) and not has_kanji(rs[i]):
        if not hira.startswith(rs[i], pos):
            return None
        pos += len(rs[i]); out.append(rs[i]); i += 1
    # trailing kana runs
    j, tail = len(rs), []
    while j > i and not has_kanji(rs[j - 1]):
        kr = rs[j - 1]
        if not hira.endswith(kr) or len(hira) - len(kr) < pos:
            return None
        hira = hira[:len(hira) - len(kr)]
        tail.append(kr); j -= 1
    # middle runs
    for k in range(i, j):
        run = rs[k]
        if not has_kanji(run):
            if not hira.startswith(run, pos):
                return None
            pos += len(run); out.append(run); continue
        nxt = None
        for m in range(k + 1, j):
            if not has_kanji(rs[m]):
                nxt = rs[m]; break
        if nxt is None:
            reading = hira[pos:]; pos = len(hira)
        else:
            idx = hira.find(nxt, pos)
            if idx < 0:
                return None
            reading = hira[pos:idx]; pos = idx
        if not reading:
            return None
        out.append('<ruby>%s<rt>%s</rt></ruby>' % (run, reading))
    out.extend(reversed(tail))
    res = ''.join(out)
    return res if '<rt>' in res else res

def morphemes(text):
    ms = []
    c = 0
    for w in tagger(text):
        surf = w.surface
        if not text.startswith(surf, c):
            return None
        kana = w.feature.kana
        hira = kata2hira(kana) if kana else ''
        ms.append({'surf': surf, 'hira': hira,
                   'pos1': w.feature.pos1 or '', 'pos2': w.feature.pos2 or ''})
        c += len(surf)
    if c != len(text):
        return None
    return ms

ATTACH_SURF = {'て', 'ば', 'つつ', 'ながら', 'たり'}

def morph_romaji(text):
    """Build romaji from morpheme readings with sokuon fix and particle fixes."""
    ms = morphemes(text)
    if ms is None:
        ro = hb(text)
    else:
        pieces = []
        pending_sokuon = False
        for i, m in enumerate(ms):
            src = m['hira'] if m['hira'] else m['surf']
            p = hb(src)
            # particle fixes
            if m['pos1'] == '助詞':
                if m['surf'] == 'は' and p == 'ha':
                    p = 'wa'
                elif m['surf'] == 'を' and p == 'wo':
                    p = 'o'
                elif m['surf'] == 'へ' and p == 'he':
                    p = 'e'
            # age counter
            if m['surf'] == '歳' and p == 'toshi':
                p = 'sai'
            # pending sokuon from previous morpheme ending in っ
            if pending_sokuon:
                if p and p[0] in 'aiueo':
                    pass  # glottal: drop
                elif p:
                    p = p[0] + p
                pending_sokuon = False
            # detect morpheme ending with sokuon
            if m['surf'].endswith('っ') and p.endswith('tsu'):
                p = p[:-3]
                pending_sokuon = True
            pieces.append((p, m))
        # join with attach rules
        parts = []
        for i, (p, m) in enumerate(pieces):
            attach = False
            if i > 0:
                prev = ms[i - 1]
                if m['pos1'] == '助動詞':
                    attach = True
                if m['surf'] in ATTACH_SURF:
                    attach = True
                if m['pos2'] == '非自立可能' and m['pos1'] == '動詞' and prev['surf'].endswith('て'):
                    attach = True
            if i > 0 and not attach:
                parts.append(' ')
            parts.append(p)
        ro = ''.join(parts)
    # long vowels
    for a, b in [('ou', 'ō'), ('uu', 'ū'), ('aa', 'ā'), ('ee', 'ē'), ('oo', 'ō'), ('ii', 'ī')]:
        ro = ro.replace(a, b)
    # punctuation spacing
    ro = re.sub(r'\s+([.,!?;:)\]）」』])', r'\1', ro)
    ro = re.sub(r'([(「『\[]) +', r'\1', ro)
    ro = re.sub(r'([.,!?;:])\s*', r'\1 ', ro)
    ro = re.sub(r'\s+', ' ', ro).strip()
    assert ' .' not in ro and ' ,' not in ro, repr(ro)
    if ro:
        # uppercase first ASCII letter
        for i, ch in enumerate(ro):
            if ch.isalpha():
                ro = ro[:i] + ch.upper() + ro[i + 1:]
                break
    return ro

def build_ja(text):
    ms = morphemes(text)
    if ms is None:
        return text
    out = []
    for m in ms:
        hira = KANJI_OVERRIDE.get(m['surf']) or m['hira']
        r = ruby_word(m['surf'], hira)
        if r is None:
            # fallback via pykakasi on surface
            h2 = ''.join(t['hira'] for t in kks.convert(m['surf']))
            r = ruby_word(m['surf'], h2) or m['surf']
        out.append(r)
    return ''.join(out)

def main():
    with open(os.path.join(BASE, 'sentences.json'), encoding='utf-8') as f:
        sents = json.load(f)['sentences']
    with open(os.path.join(BASE, 'translations_vi.json'), encoding='utf-8') as f:
        trans = json.load(f)
    n = len(sents)

    # style block from template (verbatim)
    tpl = open(TPL, encoding='utf-8').read()
    style = re.search(r'<style>.*?</style>', tpl, re.S).group(0)

    def frag(name):
        return open(os.path.join(BASE, 'frag', name), encoding='utf-8').read()

    out = []
    out.append('<!DOCTYPE html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n'
               '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
               '<title>Bài 67 — 世界にないものは、あなたの中にある | Mikako Yusa | TEDxHimi</title>\n'
               '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&family=JetBrains+Mono:wght@400;600&family=Noto+Sans+JP:wght@400;500;700&family=Noto+Serif+JP:wght@500;700&display=swap">\n')
    out.append(style + '\n</head>\n<body>\n<div class="page>\n')

    out.append(frag('frag_hero.html'))
    out.append(frag('frag_goals.html'))

    # section 02
    out.append('<section class="card" id="s2">\n<h2><span class="num">02</span> 2. Bài học — Cues 1–%d</h2>\n' % n)
    for s in sents:
        idx = s['idx']
        text = s['text']
        ja = build_ja(text)
        ro = morph_romaji(text)
        vi = trans[str(idx)]
        audio = 's%04d.mp3' % idx
        out.append(
            '<div class="line-block">\n'
            '<span class="line-tag">Câu %d · cue %d</span>\n'
            '<p class="ja jp">%s<button class="play-btn" type="button" aria-label="Nghe audio câu này" onclick="playSeg(this,\'%s\')">▶</button></p>\n'
            '<p class="ro romaji">%s</p>\n'
            '<p class="vi">%s</p>\n'
            '</div>\n' % (idx, idx, ja, audio, ro, vi))
    out.append(frag('frag_grammar_notes.html'))
    out.append('</section>\n\n')

    out.append(frag('frag_vocab.html'))
    out.append(frag('frag_exercises.html'))
    out.append(frag('frag_comprehension.html'))
    out.append(frag('frag_footer.html'))

    out.append('</div>\n<script>\nvar _au=null;\nfunction playSeg(btn,id){\n'
               '  if(_au){_au.pause();document.querySelectorAll(".play-btn.playing").forEach(function(b){b.classList.remove("playing");b.textContent="▶";});}\n'
               '  if(btn.classList.contains("playing")){_au=null;return;}\n'
               '  _au=new Audio("audio/"+id);\n'
               '  _au.onended=function(){btn.classList.remove("playing");btn.textContent="▶";};\n'
               '  btn.classList.add("playing");btn.textContent="⏸";\n'
               '  _au.play();\n'
               '}\n</script>\n</body>\n</html>\n')

    dest = os.path.join(BASE, 'index.html')
    with open(dest, 'w', encoding='utf-8') as f:
        f.write(''.join(out))
    print('wrote', dest, 'sentences:', n)

if __name__ == '__main__':
    main()
