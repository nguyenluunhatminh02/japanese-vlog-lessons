#!/usr/bin/env python3
"""Add grammar notes - v4 handles <div class=\"line\"> structure."""
import re
import glob

GRAMMAR_CSS = """
/* Grammar notes */
.grammar-note {
  margin: 8px 0 0 0;
  padding: 10px 14px;
  background: #fff8e1;
  border-left: 3px solid #ffa726;
  border-radius: 6px;
  font-size: 13.5px;
  line-height: 1.6;
}
.grammar-note strong {
  color: #e65100;
  font-weight: 600;
}
.grammar-note .pattern {
  font-family: var(--jp);
  font-size: 14px;
  color: #bf360c;
  margin: 2px 0;
  display: block;
}
@media (prefers-color-scheme: dark) {
  .grammar-note {
    background: #2a2520;
    border-left-color: #ff9800;
  }
  .grammar-note strong { color: #ffb74d; }
  .grammar-note .pattern { color: #ffcc80; }
}
"""

def analyze_grammar(ja_text):
    """Analyze Japanese sentence and return grammar explanation."""
    clean = re.sub(r'<[^>]+>', '', ja_text)
    clean = re.sub(r'\s+', ' ', clean).strip()

    notes = []

    # Copula
    if re.search(r'です$|です。', clean):
        notes.append('<span class="pattern">〜です</span><strong>です</strong> = là (lịch sự).')
    elif re.search(r'だ$|だ。', clean):
        notes.append('<span class="pattern">〜だ</span><strong>だ</strong> = là (thông tục).')

    # Polite verbs
    if re.search(r'ます$|ます。', clean):
        notes.append('<span class="pattern">〜ます</span><strong>ます</strong> = thể lịch sự.')
    elif re.search(r'ました$|ました。', clean):
        notes.append('<span class="pattern">〜ました</span><strong>ました</strong> = quá khứ lịch sự.')
    elif re.search(r'ましょう$|ましょう。', clean):
        notes.append('<span class="pattern">〜ましょう</span><strong>ましょう</strong> = hãy cùng làm (mời gọi).')

    # Specific patterns
    if 'てきます' in clean or 'てくる' in clean:
        notes.append('<span class="pattern">〜てきます</span><strong>てきます</strong> = đi làm gì rồi về.')

    if 'ので' in clean:
        notes.append('<span class="pattern">〜ので</span><strong>ので</strong> = vì (lịch sự).')

    if 'から' in clean and 'ので' not in clean:
        if re.search(r'から、|から$', clean):
            notes.append('<span class="pattern">〜から</span><strong>から</strong> = vì / từ đâu.')

    if 'とき' in clean or '時' in clean:
        notes.append('<span class="pattern">〜とき</span><strong>とき</strong> = khi, lúc.')

    if '初めて' in clean:
        notes.append('<span class="pattern">初めて</span><strong>初めて</strong> = lần đầu tiên.')

    if 'と思います' in clean:
        notes.append('<span class="pattern">〜と思います</span><strong>と思います</strong> = tôi nghĩ rằng...')

    if 'ながら' in clean:
        notes.append('<span class="pattern">〜ながら</span><strong>ながら</strong> = vừa...vừa.')

    if 'たら' in clean:
        notes.append('<span class="pattern">〜たら</span><strong>たら</strong> = nếu / khi.')

    if 'ても' in clean:
        notes.append('<span class="pattern">〜ても</span><strong>ても</strong> = dù cho.')

    if 'てください' in clean:
        notes.append('<span class="pattern">〜てください</span><strong>てください</strong> = xin hãy làm.')

    if 'ている' in clean or 'てます' in clean:
        notes.append('<span class="pattern">〜ている/てます</span><strong>ている</strong> = đang làm (tiếp diễn).')

    # Particles
    particles = []
    if 'は' in clean and 'こんにちは' not in clean:
        particles.append('は (chủ đề)')
    if 'が' in clean:
        particles.append('が (chủ ngữ)')
    if 'を' in clean:
        particles.append('を (tân ngữ)')
    if 'に' in clean:
        particles.append('に (đến/lúc)')
    if 'で' in clean and 'です' not in clean:
        particles.append('で (bằng/tại)')
    if 'へ' in clean:
        particles.append('へ (hướng đến)')

    if particles and len(notes) < 2:
        notes.append('<strong>Trợ từ:</strong> ' + '; '.join(particles[:3]) + '.')

    if not notes:
        notes.append('<strong>Ngữ pháp:</strong> Cấu trúc cơ bản với trợ từ và động từ thông dụng.')

    return '<div class="grammar-note">' + '<br>'.join(notes[:2]) + '</div>'

def add_grammar_to_file(filepath):
    """Add grammar notes - handles <div class=\"line\"> structure."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content

    # Add CSS if missing
    if '.grammar-note' not in content:
        content = content.replace('</style>', GRAMMAR_CSS + '</style>')

    # Pattern 1: <div class=\"line\"> with <p class=\"jp-sent\">, <p class=\"romaji\">, <p class=\"vi\">
    pattern1 = r'(<div class=\"line\">\s*<p class=\"jp-sent\">.*?</p>\s*<p class=\"romaji\">.*?</p>\s*<p class=\"vi\">.*?</p>\s*)(</div>)'

    def add_note_line(match):
        block = match.group(1)
        closing = match.group(2)

        # Skip if already has grammar note
        if 'grammar-note' in block:
            return match.group(0)

        # Extract Japanese
        ja_match = re.search(r'<p class=\"jp-sent\">(.*?)</p>', block, re.DOTALL)
        if not ja_match:
            return match.group(0)

        ja_text = ja_match.group(1)
        grammar_html = analyze_grammar(ja_text)

        return block + grammar_html + '\n' + closing

    content = re.sub(pattern1, add_note_line, content, flags=re.DOTALL)

    # Pattern 2: <div class=\"line-block\"> (already handled but ensure)
    pattern2 = r'(<div class=\"line-block\">\s*<p class=\"ja jp\">.*?</p>\s*<p class=\"ro romaji\">.*?</p>\s*<p class=\"vi\">.*?</p>\s*)(</div>)'

    def add_note_lineblock(match):
        block = match.group(1)
        closing = match.group(2)

        if 'grammar-note' in block:
            return match.group(0)

        ja_match = re.search(r'<p class=\"ja jp\">(.*?)</p>', block, re.DOTALL)
        if not ja_match:
            return match.group(0)

        ja_text = ja_match.group(1)
        grammar_html = analyze_grammar(ja_text)

        return block + grammar_html + '\n' + closing

    content = re.sub(pattern2, add_note_lineblock, content, flags=re.DOTALL)

    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

    return content.count('class=\"grammar-note\"')

def main():
    files = sorted(glob.glob('bai_*.html'))
    total = 0

    for f in files:
        count = add_grammar_to_file(f)
        print(f'{f}: {count} notes')
        total += count

    print(f'\nTotal: {total} notes in {len(files)} files')

if __name__ == '__main__':
    main()