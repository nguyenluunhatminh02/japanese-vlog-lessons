#!/usr/bin/env python3
"""Add grammar notes to all vlog lesson files - v2 handles both structures."""
import re
import os
import glob

# CSS for grammar notes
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
    # Remove HTML tags
    clean = re.sub(r'<[^>]+>', '', ja_text)
    clean = re.sub(r'\s+', ' ', clean).strip()

    notes = []

    # Copula patterns
    if re.search(r'です$|です。', clean):
        notes.append('<span class="pattern">〜です</span><strong>です (desu)</strong> = là, cấu trúc câu lịch sự cơ bản.')
    elif re.search(r'だ$|だ。', clean):
        notes.append('<span class="pattern">〜だ</span><strong>だ (da)</strong> = là, thể thông tục (thân mật hơn です).')

    # Polite verb endings
    if re.search(r'ます$|ます。', clean):
        notes.append('<span class="pattern">〜ます</span><strong>ます (masu)</strong> = thể lịch sự của động từ.')
    elif re.search(r'ました$|ました。', clean):
        notes.append('<span class="pattern">〜ました</span><strong>ました</strong> = quá khứ lịch sự.')

    # Te-form connections
    if re.search(r'て|で', clean) and not re.search(r'てきます|てください', clean):
        if re.search(r'て、', clean) or re.search(r'で、', clean):
            notes.append('<span class="pattern">〜て/で</span>Thể て nối tiếp câu hoặc chỉ phương tiện.')

    # Specific patterns
    if 'てきます' in clean or 'てくる' in clean:
        notes.append('<span class="pattern">〜てきます</span><strong>てきます</strong> = đi làm gì rồi về.')

    if 'てください' in clean:
        notes.append('<span class="pattern">〜てください</span><strong>てください</strong> = xin vui lòng làm gì.')

    if 'ので' in clean:
        notes.append('<span class="pattern">〜ので</span><strong>ので (node)</strong> = vì, bởi vì (lịch sự hơn から).')

    if 'から' in clean and 'ので' not in clean:
        if re.search(r'から、|から$', clean):
            notes.append('<span class="pattern">〜から</span><strong>から (kara)</strong> = vì, từ đâu.')

    if 'とき' in clean or '時' in clean:
        notes.append('<span class="pattern">〜とき/時</span><strong>とき (toki)</strong> = khi, lúc.')

    if 'か迷' in clean or 'か迷う' in clean:
        notes.append('<span class="pattern">〜か迷う</span><strong>か迷う (ka mayou)</strong> = phân vân không biết có nên...')

    if 'どちら' in clean:
        notes.append('<span class="pattern">どちら</span><strong>どちら (dochira)</strong> = cái nào (lịch sự).')

    if '初めて' in clean:
        notes.append('<span class="pattern">初めて</span><strong>初めて (hajimete)</strong> = lần đầu tiên.')

    if 'と思います' in clean:
        notes.append('<span class="pattern">〜と思います</span><strong>と思います</strong> = tôi nghĩ rằng...')

    if 'ないで' in clean:
        notes.append('<span class="pattern">〜ないで</span><strong>ないで</strong> = đừng làm gì / mà không làm gì.')

    if 'ながら' in clean:
        notes.append('<span class="pattern">〜ながら</span><strong>ながら (nagara)</strong> = vừa...vừa (làm 2 việc cùng lúc).')

    if 'ば' in clean and '場合' not in clean:
        if re.search(r'れば|ければ|えば', clean):
            notes.append('<span class="pattern">〜ば</span><strong>ば (ba)</strong> = nếu (điều kiện).')

    if 'たら' in clean:
        notes.append('<span class="pattern">〜たら</span><strong>たら (tara)</strong> = nếu / khi (điều kiện).')

    if 'ても' in clean:
        notes.append('<span class="pattern">〜ても</span><strong>ても (temo)</strong> = dù cho / cho dù.')

    if 'ない' in clean and 'くない' not in clean and 'ないで' not in clean:
        if re.search(r'ない$|ない。|ない、', clean):
            notes.append('<span class="pattern">〜ない</span><strong>ない</strong> = thể phủ định.')

    # Particles
    particles_found = []
    if 'は' in clean and not re.search(r'こんにちは', clean):
        particles_found.append('は (wa) = trợ từ chủ đề')
    if 'が' in clean:
        particles_found.append('が (ga) = trợ từ chủ ngữ')
    if 'を' in clean:
        particles_found.append('を (o) = trợ từ tân ngữ')
    if 'に' in clean:
        particles_found.append('に (ni) = đến đâu / vào lúc')
    if 'で' in clean and 'です' not in clean:
        particles_found.append('で (de) = bằng / tại')
    if 'と' in clean:
        particles_found.append('と (to) = và / với')
    if 'も' in clean:
        particles_found.append('も (mo) = cũng')

    if particles_found and len(notes) < 2:
        notes.append('<strong>Trợ từ:</strong> ' + '; '.join(particles_found[:3]) + '.')

    # Default if nothing found
    if not notes:
        notes.append('<strong>Ngữ pháp:</strong> Câu sử dụng cấu trúc cơ bản với các trợ từ và động từ thông dụng.')

    return '<div class="grammar-note">' + '<br>'.join(notes[:2]) + '</div>'

def add_grammar_to_file(filepath):
    """Add grammar notes to a lesson file - handles both structures."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content

    # Add CSS if not present
    if '.grammar-note' not in content:
        content = content.replace('</style>', GRAMMAR_CSS + '</style>')

    # Structure 1: line-block (already handled by v1)
    def add_note_lineblock(match):
        block = match.group(0)
        ja_match = re.search(r'<p class="ja jp">(.*?)</p>', block, re.DOTALL)
        if not ja_match:
            return block
        ja_text = ja_match.group(1)

        if 'grammar-note' in block:
            return block

        grammar_html = analyze_grammar(ja_text)

        vi_match = re.search(r'(<p class="vi">.*?</p>)', block, re.DOTALL)
        if vi_match:
            new_block = block.replace(vi_match.group(1), vi_match.group(1) + '\n' + grammar_html)
            return new_block

        return block

    content = re.sub(r'<div class="line-block">.*?</div>', add_note_lineblock, content, flags=re.DOTALL)

    # Structure 2: simple <p class="ja"> blocks (for bai_06, 07, 10-14)
    # Find pattern: <p class="ja">...</p> ... <p class="vi">...</p>
    # Insert grammar note after <p class="vi">

    def add_note_simple(match):
        ja_p = match.group(1)
        vi_p = match.group(2)

        # Extract Japanese text
        ja_text = re.sub(r'<[^>]+>', '', ja_p)

        # Check if grammar note already exists after this vi
        after_vi = content[match.end():match.end()+200]
        if 'grammar-note' in after_vi:
            return match.group(0)

        grammar_html = analyze_grammar(ja_text)
        return ja_p + '\n' + vi_p + '\n' + grammar_html

    # Match: <p class="ja">...</p> ... <p class="vi">...</p>
    pattern = r'(<p class="ja">.*?</p>.*?<p class="vi">.*?</p>)'
    content = re.sub(pattern, add_note_simple, content, flags=re.DOTALL)

    # Write back if changed
    if content != original_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

    # Count grammar notes
    count = content.count('class="grammar-note"')
    return count

def main():
    """Process all lesson files."""
    files = sorted(glob.glob('bai_*.html'))
    total_notes = 0

    for f in files:
        count = add_grammar_to_file(f)
        print(f'{f}: {count} grammar notes')
        total_notes += count

    print(f'\nTotal: {total_notes} grammar notes in {len(files)} files')

if __name__ == '__main__':
    main()