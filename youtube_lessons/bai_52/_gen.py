#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate complete HTML for Bài 52 - Christmas podcast lesson"""

import json
import re
import pykakasi
import fugashi
from pathlib import Path

# Initialize kakasi
kakasi = pykakasi.kakasi()
kakasi.setMode("H","H")  # Hiragana
kakasi.setMode("K","K")  # Katakana
kakasi.setMode("J","H")  # Japanese to Hiragana
conv = kakasi.getConverter()

# Initialize fugashi for better readings
tagger = fugashi.Tagger()

def get_reading(word):
    """Get reading for a word using fugashi"""
    tagged = tagger(word)
    if tagged:
        return tagged[0].feature.kana or word
    return word

def to_hiragana(text):
    """Convert kanji to hiragana"""
    return conv.do(text)

def generate_ruby(text):
    """Generate ruby markup for kanji"""
    result = []
    i = 0
    while i < len(text):
        char = text[i]
        # Check if character is kanji
        if '\u4e00' <= char <= '\u9fff':
            # Find the extent of kanji sequence
            j = i
            while j < len(text) and '\u4e00' <= text[j] <= '\u9fff':
                j += 1
            kanji_seq = text[i:j]
            # Get reading using fugashi
            reading = to_hiragana(kanji_seq)
            # Ensure reading doesn't contain kanji
            if not any('\u4e00' <= c <= '\u9fff' for c in reading):
                result.append(f'<ruby>{kanji_seq}<rt>{reading}</rt></ruby>')
            else:
                result.append(kanji_seq)
            i = j
        else:
            result.append(char)
            i += 1
    return ''.join(result)

def hiragana_to_romaji(hira):
    """Convert hiragana to romaji (Hepburn)"""
    # Mapping table
    mapping = {
        'あ':'a','い':'i','う':'u','え':'e','お':'o',
        'か':'ka','き':'ki','く':'ku','け':'ke','こ':'ko',
        'さ':'sa','し':'shi','す':'su','せ':'se','そ':'so',
        'た':'ta','ち':'chi','つ':'tsu','て':'te','と':'to',
        'な':'na','に':'ni','ぬ':'nu','ね':'ne','の':'no',
        'は':'ha','ひ':'hi','ふ':'fu','へ':'he','ほ':'ho',
        'ま':'ma','み':'mi','む':'mu','め':'me','も':'mo',
        'や':'ya','ゆ':'yu','よ':'yo',
        'ら':'ra','り':'ri','る':'ru','れ':'re','ろ':'ro',
        'わ':'wa','を':'wo','ん':'n',
        'が':'ga','ぎ':'gi','ぐ':'gu','げ':'ge','ご':'go',
        'ざ':'za','じ':'ji','ず':'zu','ぜ':'ze','ぞ':'zo',
        'だ':'da','づ':'zu','で':'de','ど':'do',
        'ば':'ba','び':'bi','ぶ':'bu','べ':'be','ぼ':'bo',
        'ぱ':'pa','ぴ':'pi','ぷ':'pu','ぺ':'pe','ぽ':'po',
        'きゃ':'kya','きゅ':'kyu','きょ':'kyo',
        'しゃ':'sha','しゅ':'shu','しょ':'sho',
        'ちゃ':'cha','ちゅ':'chu','ちょ':'cho',
        'にゃ':'nya','にゅ':'nyu','にょ':'nyo',
        'ひゃ':'hya','ひゅ':'hyu','ひょ':'hyo',
        'みゃ':'mya','みゅ':'myu','みょ':'myo',
        'りゃ':'rya','りゅ':'ryu','りょ':'ryo',
        'ぎゃ':'gya','ぎゅ':'gyu','ぎょ':'gyo',
        'じゃ':'ja','じゅ':'ju','じょ':'jo',
        'びゃ':'bya','びゅ':'byu','びょ':'byo',
        'ぴゃ':'pya','ぴゅ':'pyu','ぴょ':'pyo',
        'ぁ':'a','ぃ':'i','ぅ':'u','ぇ':'e','ぉ':'o',
        'っ':'',  # doubled consonant handled separately
        'ー':'-',
    }
    
    result = []
    i = 0
    while i < len(hira):
        # Check for small tsu (っ) - doubled consonant
        if hira[i] == 'っ' and i + 1 < len(hira):
            next_char = hira[i+1]
            if next_char in ['k','s','t','p']:
                result.append(next_char)
            elif next_char in mapping and len(mapping[next_char]) > 0:
                result.append(mapping[next_char][0])
            i += 1
            continue
        
        # Check for combination (2-char)
        if i + 1 < len(hira):
            combo = hira[i:i+2]
            if combo in mapping:
                result.append(mapping[combo])
                i += 2
                continue
        
        # Single char
        char = hira[i]
        if char in mapping:
            result.append(mapping[char])
        elif char.isalpha():
            result.append(char.lower())
        elif char in '。、！？':
            result.append('')  # Remove punctuation, add later
        else:
            result.append(char)
        i += 1
    
    romaji = ''.join(result)
    
    # Handle long vowels
    romaji = re.sub(r'ou', 'ō', romaji)
    romaji = re.sub(r'oo', 'ō', romaji)
    romaji = re.sub(r'uu', 'ū', romaji)
    romaji = re.sub(r'ee', 'ē', romaji)
    romaji = re.sub(r'ii', 'ī', romaji)
    
    # Clean up
    romaji = romaji.replace('--', '-')
    romaji = re.sub(r'\s+', ' ', romaji)
    
    return romaji.strip()

def generate_romaji(text):
    """Generate romaji from Japanese text"""
    hira = to_hiragana(text)
    romaji = hiragana_to_romaji(hira)
    # Capitalize first letter
    if romaji:
        romaji = romaji[0].upper() + romaji[1:]
    return romaji

# Vietnamese translations for all 198 sentences
vi_translations = {
    1: "Xin chào mọi người! Mình là Reira từ Bite Size Japanese. Mọi người có khỏe không?",
    2: "Podcast này giúp bạn học tiếng Nhật tự nhiên như đang nói chuyện với bạn bè.",
    3: "Lần này, sắp đến Giáng sinh rồi nên chúng ta hãy nói về Giáng sinh nhé!",
    4: "Mọi người có thích Giáng sinh không? Các bạn có ăn mừng không?",
    5: "Hay là các bạn không quan tâm lắm? Thế nào nhỉ?",
    6: "Giáng sinh năm nay tôi dự định ăn mừng ở Úc. Thực ra bây giờ Úc đang là mùa hè.",
    7: "Có lẽ ngày Giáng sinh nhiệt độ sẽ trên 30 độ nhỉ?",
    8: "Mọi người có thể tưởng tượng được Giáng sinh nóng không? Thế nào nhỉ?",
    9: "Vì tôi đến từ Nhật nên quả thực Giáng sinh mà nóng thì...",
    10: "Hơn nữa, đến 9 giờ tối trời vẫn còn sáng, cảm giác thật kỳ lạ.",
    11: "Cuối tuần trước, tôi đã đi chợ Giáng sinh với bạn bè.",
    12: "Hôm đó nhiệt độ khoảng 40 độ, không hề lãng mạn chút nào.",
    13: "Nói chung là... nóng! Thú thật là cảm thấy hơi kỳ lạ.",
    14: "Hôm nay tôi sẽ nói về cách gia đình tôi ăn mừng Giáng sinh và sự khác biệt với Nhật Bản.",
    15: "Cũng như những kỷ niệm Giáng sinh của tôi, tôi muốn trò chuyện với mọi người.",
    16: "Tôi nghĩ nếu mọi người đã từng ăn mừng Giáng sinh...",
    17: "Mọi người đã tin ông già Noel đến năm bao nhiêu tuổi? Gia đình tôi ở Nhật thì...",
    18: "Thú thật là gia đình tôi không phải type ăn mừng Giáng sinh, nhưng khi tôi còn nhỏ...",
    19: "Họ đã nói với tôi rằng 'Ông già Noel có thật đấy'. Và tôi nghĩ tôi đã tin điều đó đến khoảng 6, 7 tuổi.",
    20: "Vào một buổi sáng Giáng sinh, khi tôi thức dậy...",
    21: "Có một món quà được đặt ở đầu giường. Trên gối ấy.",
    22: "Tôi nghĩ đó là 'lịch gỡ từng ngày', loại lịch mỗi ngày gỡ một trang.",
    23: "Tôi nghĩ mỗi trang có hình ảnh những chú mèo dễ thương.",
    24: "Tôi nhớ mang máng đó là món quà như vậy.",
    25: "Mọi người khi nhỏ có tin những điều kỳ diệu như ông già Noel không?",
    26: "Tôi không记得 mình biết 'ông già Noel là giả' như thế nào.",
    27: "Nhưng ngày xưa tôi đã tin. Ngày xưa, bố tôi hay nói những điều kỳ lạ và thú vị.",
    28: "Ví dụ, mọi người có biết 'tháp sắt' không? Những đường dây điện chạy qua phố phải không?",
    29: "Tháp cao支撑那些电线叫做'铁塔'。其实我以前...",
    30: "Tôi đã thực sự tin rằng 'đêm đến, những tháp sắt đi bộ trên đường'.",
    31: "Vì vậy, khi đường cũ đi, trên mặt đường có vết nứt nhỏ...",
    32: "Tôi đã thực sự nghĩ đó là dấu vết của tháp sắt đi qua.",
    33: "Đó là vì bố tôi đã dạy tôi như vậy. Ngày xưa, cảm giác như vậy đấy.",
    34: "Mọi người có bài hát nào nghe vào Giáng sinh không? Nổi tiếng thì có Wham!",
    35: "Last Christmas... ♪ Last Christmas... Nếu ở Nhật thì...",
    36: "Có bài 'Christmas Eve' của Yamashita Tatsuro rất nổi tiếng.",
    37: "Mọi người đã nghe bài này chưa? À thì... ♪ Christmas Eve...",
    38: "Silent night... đại loại như vậy. Tôi hát dở lắm, xin lỗi. Đại loại như vậy.",
    39: "Tôi thích bài này lắm! Bài 'Christmas Eve' ấy. Nếu được, mọi người...",
    40: "Hãy thử tìm trên YouTube và nghe nhé! Rất đúng không khí Giáng sinh.",
    41: "Rất đáng xem! Vậy, mỗi khi Giáng sinh đến, mọi người có xem phim gì không?",
    42: "Nhắc đến Giáng sinh thì có lẽ là 'Home Alone' nhỉ.",
    43: "Nhưng tôi đã xem 'Home Alone' nhiều lần khi còn nhỏ nên lớn rồi không xem nữa.",
    44: "Dù sao đó cũng là phim dành cho trẻ em. Hôm qua tôi đã xem anime Nhật.",
    45: "'Tokyo Godfathers' - đây là câu chuyện từ Giáng sinh đến cuối năm.",
    46: "Mọi người đã nghe chưa? Phim này cảm động lắm đấy.",
    47: "Những người vô gia cư ở Tokyo, vào ngày Giáng sinh...",
    48: "Đã nhặt một em bé bị bỏ ở bãi rác.",
    49: "Câu chuyện về em bé và những người vô gia cư, nhưng mọi người đều có cuộc đời khó khăn.",
    50: "Cuộc đời đầy gian nan, thật phức tạp, nhiều cảm xúc trào dâng.",
    51: "Tôi đã khóc rất nhiều. Ai thích anime thì rất đáng xem.",
    52: "Anime cũ, năm 2003, nhưng không hề cũ chút nào.",
    53: "Được làm rất tỉ mỉ và đẹp đẽ đến từng chi tiết.",
    54: "Xem những anime như vậy, tôi thấy rất tự hào về Nhật Bản.",
    55: "Vào dịp Giáng sinh, tôi thường xem 'Nhật ký Bridget Jones'.",
    56: "Đây là phim hài của Anh. Mọi người đã xem chưa?",
    57: "Buồn cười lắm, nếu chưa xem thì hãy xem nhé!",
    58: "Xem bao nhiêu lần cũng cười lớn! Thật sự rất hay, tôi thích lắm.",
    59: "À, năm nay tôi đang ở nhà bố mẹ chồng.",
    60: "Tôi ăn mừng Giáng sinh với bố mẹ chồng, nhưng tôi chưa làm gì cả.",
    61: "Có lẽ chỉ chuẩn bị quà thôi? Mẹ của Jack, mẹ chồng tôi, đã chuẩn bị mọi thứ.",
    62: "Từ trang trí nhà cửa đến chuẩn bị cây thông, rồi cả món ăn Giáng sinh...",
    63: "Mẹ của Jack sẽ chuẩn bị tất cả.",
    64: "Vì vậy, thú thật là tôi hầu như không phải làm gì.",
    65: "Tôi đang ở trong môi trường tuyệt vời để tận hưởng Giáng sinh.",
    66: "Tôi thấy cách gia đình Jack ăn mừng Giáng sinh rất thoải mái.",
    67: "Vào ngày Giáng sinh, 25, mọi người đều dậy muộn, khoảng 8, 9 giờ.",
    68: "Rồi từ từ thư giãn, ăn sáng, rồi đến thời gian mở quà dưới cây thông.",
    69: "Mọi người ở nhà đặt quà ở đâu?",
    70: "Ở Nhật, tôi thấy nhiều người đặt quà bên cạnh gối.",
    71: "Ở Úc, họ đặt dưới cây thông. Còn quà cho gia đình...",
    72: "Gia đình Jack, họ tặng bất cứ quà gì.",
    73: "Ví dụ: tất, đồ lót rẻ, pyjama, bánh kẹo, sô-cô-la...",
    74: "Tất cả được gói trong túi, gói quà rồi tặng.",
    75: "Tôi đã rất ngạc nhiên! Vì ở Nhật, khi nói đến quà Giáng sinh...",
    76: "Tôi có ấn tượng là tặng một món quà đắt tiền, đẹp.",
    77: "Vì vậy, tôi nghĩ việc tặng quà mà không quan tâm đến giá cả...",
    78: "Là một điều khá hay.",
    79: "Mọi người cùng mở quà, rồi sau đó mẹ của Jack...",
    80: "Bắt đầu chuẩn bị bữa tối Giáng sinh. Mẹ của Jack là người Anh...",
    81: "Nên món ăn Giáng sinh cũng theo phong cách Anh. Nướng nhiều loại rau trong lò.",
    82: "Bí ngô, khoai tây, cà rốt, súp lơ, bông cải xanh... đủ loại.",
    83: "Cũng chuẩn bị nhiều loại thịt. Tất nhiên có gà tây, rồi gà...",
    84: "Bánh nhân thịt heo, xúc xích quấn bacon nướng... rất nhiều!",
    85: "Cuối cùng ăn như thế nào? Mỗi người cầm đĩa vào bếp...",
    86: "Giống như nhà hàng buffet...",
    87: "Trong tiếng Nhật gọi là 'buffet'. Rau và thịt trong bếp...",
    88: "Mỗi người tự lấy phần mình thích vào đĩa. Phong cách như vậy.",
    89: "Cuối cùng rưới sốt gravy lên trên và ăn.",
    90: "Nghe nói đó là phong cách Anh.",
    91: "Thực ra, 2 năm trước tôi cũng đã đến Úc vào ngày Giáng sinh...",
    92: "Và ăn tối Giáng sinh. Thật sự rất tốt cho sức khỏe.",
    93: "Rau nướng, thịt và sốt gravy... protein và rau...",
    94: "Tôi nghĩ đó là bữa ăn rất tốt cho cơ thể. Cuối cùng là bánh...",
    95: "Ăn trái cây và bánh. Sau bữa tối, mọi người vừa uống rượu...",
    96: "Vừa chơi board game, vừa trò chuyện vui vẻ...",
    97: "Đó là cách gia đình chồng tôi ăn mừng Giáng sinh. Thế nào? Có giống mọi người không?",
    98: "Hơi khác nhỉ? Tùy người, có người đi ăn nhà hàng sang trọng...",
    99: "Hoặc tham gia sự kiện Giáng sinh...",
    100: "Hoặc đi du lịch, mỗi người một cách. Ở Nhật thì...",
    101: "Giáng sinh ở Nhật, như mọi người đã biết, không phải là ngày dành cho gia đình...",
    102: "Mà là ngày dành cho các cặp đôi.",
    103: "Vì vậy, ở Nhật, các cặp đôi...",
    104: "Thường đi ăn ở nhà hàng sang trọng vào ngày Giáng sinh.",
    105: "Và thú vị là, người Nhật thường đi ăn vào ngày 24, đêm Giáng sinh.",
    106: "Thực ra, khi tôi còn hẹn hò với bạn trai người Nhật, tôi cũng đi ăn vào ngày 24.",
    107: "Vì vậy, ngày xưa tôi thực sự nghĩ Giáng sinh là ngày 24.",
    108: "Tôi nghĩ là ngày 24 chứ không phải 25. Có lẽ vì ngày 24 mọi người cố gắng nhiều hơn.",
    109: "Hơi kỳ lạ nhỉ. À, và như mọi người đã biết...",
    110: "Ở Nhật, vào ngày Giáng sinh, người ta thường ăn KFC và bánh kem dâu.",
    111: "Mọi người đã ăn bánh kem dâu chưa?",
    112: "Ở Nhật, khi nói đến bánh kem, đó chính là bánh kem dâu.",
    113: "Đúng nghĩa đại diện cho bánh kem. Bánh xốp mềm, mịn...",
    114: "Với kem tươi ở trên, và dâu tây tươi.",
    115: "Một chiếc bánh rất đơn giản. Đây là loại bánh mà tiệm bánh Nhật...",
    116: "Đã làm cách đây khoảng 100 năm, phù hợp với khẩu vị người Nhật...",
    117: "Tôi đã nghe vậy.",
    118: "Vì vậy, có lẽ bánh kem dâu là bánh siêu Nhật Bản.",
    119: "Ở nước mọi người có bánh kem dâu không? Nếu có hãy cho tôi biết nhé.",
    120: "À, phải rồi, khi tôi còn ở Nhật, vào đêm Giáng sinh...",
    121: "Sau khi đi ăn về, tôi thường đi xem illumination.",
    122: "Ở Nhật, các thành phố lớn có sự kiện illumination rất đẹp.",
    123: "Cũng thường có sự kiện chợ Giáng sinh. Khi tôi sống ở Kansai...",
    124: "Năm nào tôi cũng đi chợ Giáng sinh Đức ở Osaka...",
    125: "Và đi xem illumination. Đông người lắm, cực kỳ đông...",
    126: "Nhưng Giáng sinh thật đặc biệt.",
    127: "Đêm đến, xem illumination đẹp, quên mất đông người...",
    128: "Tinh thần cũng phấn chấn, cảm thấy vui.",
    129: "So với Úc, tôi cảm thấy illumination và chợ Giáng sinh của Nhật...",
    130: "Tuyệt vời hơn. Úc mới là quê hương của Giáng sinh...",
    131: "Nhưng illumination và chợ của Nhật lại tuyệt hơn.",
    132: "Vì vậy, nếu mọi người có dịp đến Nhật vào dịp Giáng sinh...",
    133: "Hãy nhất định trải nghiệm illumination và chợ Giáng sinh nhé.",
    134: "Hãy thử xem nhé.",
    135: "Nhưng thú thật, ban đầu tôi không thích Giáng sinh lắm.",
    136: "Tôi sống với bố và em gái đến khoảng 24 tuổi.",
    137: "Lúc đó không có tiền, và bố tôi cũng không phải type ăn mừng Giáng sinh nghiêm túc.",
    138: "Vì vậy, vào dịp Giáng sinh, khi đi dạo phố...",
    139: "Thấy mọi người vui vẻ, illumination đẹp, phố xá nhộn nhịp...",
    140: "Tôi thường cảm thấy cô đơn.",
    141: "Và lúc đó, khi đi chơi với bạn trai vào đêm Giáng sinh...",
    142: "Tôi cảm thấy tội lỗi khi bỏ bố và em gái ở nhà để tận hưởng Giáng sinh.",
    143: "Cảm giác như đang làm điều gì đó xấu, cảm giác hối hận.",
    144: "Đó là cảm giác như vậy.",
    145: "Vì vậy, thú thật, đến bây giờ tôi không phải type muốn ăn mừng Giáng sinh lắm.",
    146: "Tôi chỉ theo gia đình mình thôi, nhưng mẹ của Jack lại là người rất muốn ăn mừng...",
    147: "Nên bây giờ tôi theo mẹ, và giúp đỡ những gì có thể.",
    148: "Lần này, thực ra có một điều tôi mong đợi vào Giáng sinh.",
    149: "Đó là, năm nay, gia đình bố mẹ Jack và tôi...",
    150: "Khi ăn tối Giáng sinh, mẹ của Jack đã nói...",
    151: "Rằng tôi có thể mời bạn bè ở chỗ làm đến.",
    152: "Bạn bè ở chỗ làm tôi mới có gần đây, hầu hết đang ở Úc với visa working holiday hoặc visa học sinh.",
    153: "Vì vậy, họ không có gia đình ở Úc.",
    154: "Vì vậy, tôi cũng hơi lo lắng. Giáng sinh mọi người sẽ làm gì nhỉ?",
    155: "Có lẽ ở nhà một mình? Hay nếu có tiệc với bạn bè thì tốt...",
    156: "Nhưng có lẽ ở nhà một mình? Thế nào nhỉ? Tôi hơi lo.",
    157: "Tôi hơi lo.",
    158: "Rồi, mẹ của Jack nói có thể mời bạn bè đến.",
    159: "Hơn nữa, còn nói có thể cho bạn bè ở lại nhà.",
    160: "Vì vậy, tôi dự định mời bạn bè đến ăn tối. Tôi rất vui.",
    161: "Tôi nghĩ, đây có lẽ là tinh thần Giáng sinh.",
    162: "Không chỉ nghĩ về bản thân, về gia đình mình...",
    163: "Mà còn quan tâm đến những người xung quanh.",
    164: "Vì vậy, tôi rất mong đợi việc mời bạn bè. Sẽ như thế nào nhỉ?",
    165: "Mọi người năm nay sẽ đón Giáng sinh như thế nào?",
    166: "Tất nhiên, có người ở nhà một mình, có người ở với người khác.",
    167: "Tôi, thú thật, tuy ít bạn nhưng lại là type không giỏi ở một mình.",
    168: "Có người đi nhà hàng một mình...",
    169: "Đi du lịch một mình, đi chơi...",
    170: "Tôi không thể làm vậy, hay đúng hơn là không muốn.",
    171: "Mọi người là type nào? Có đi du lịch một mình không?",
    172: "Thú thật, tôi chưa bao giờ đi du lịch một mình. À...",
    173: "Tôi là type muốn làm những việc vui vẻ như du lịch với bạn thân.",
    174: "Nếu thực sự ở một mình, tôi nghĩ tôi sẽ chỉ làm việc nhà, làm việc...",
    175: "Làm những việc nhàm chán hàng ngày. Vì vậy, thú thật, bây giờ tôi đang gặp khó khăn.",
    176: "Chồng tôi đang làm việc ở nhà tù.",
    177: "Ca làm việc năm đầu tiên ở nhà tù rất vất vả.",
    178: "Từ hôm nay, 7 ngày liên tục làm ca đêm. 'Ca đêm' là làm việc ban đêm.",
    179: "Bắt đầu lúc 11:30, kết thúc lúc 7:30 sáng. 7 ngày liên tục.",
    180: "Vì vậy, không thể ngủ cùng nhau. Hơn nữa, cuối tuần anh ấy cũng làm việc nên tôi ở nhà một mình.",
    181: "Thú thật, tôi đang lo nên làm gì.",
    182: "Khoảng 1 tháng nay, anh ấy sống như vậy, nhưng khi tôi ở nhà bố mẹ Jack một mình...",
    183: "Vào cuối tuần, tôi cảm thấy rất buồn chán, thấy ghét.",
    184: "Dù sao cũng muốn làm gì đó, muốn ra khỏi chỗ này...",
    185: "Nên tôi đang suy nghĩ nên mời bạn không? Nên làm gì?",
    186: "Tôi đang lo lắng...",
    187: "Nếu có thể tận hưởng việc lái xe một mình, đi biển thì tốt...",
    188: "Tôi thích đi dạo một mình, nhưng...",
    189: "Đi dạo một mình, đi cùng một chỗ thì không có cảm giác đặc biệt...",
    190: "À, xin lỗi, đó chỉ là lời phàn nàn thôi.",
    191: "Tôi đang suy nghĩ nên làm gì vào cuối tuần.",
    192: "Trò chuyện hơi nhiều, nhưng lần này tôi đã nói về Giáng sinh.",
    193: "Thật sự, năm 2026 cũng trôi qua nhanh nhỉ. Mọi người có một năm tốt không?",
    194: "Podcast năm 2026 đã duy trì ổn định...",
    195: "Và được rất nhiều người nghe, thật tốt!",
    196: "Hãy tiếp tục ủng hộ năm 2027 nhé!",
    197: "Và nếu ai muốn học tiếng Nhật qua podcast nhiều hơn...",
    198: "Hãy thử xem Patreon membership của tôi nhé! Cảm ơn mọi người! Vậy, mọi người đã mệt rồi, hẹn gặp lại! Tạm biệt!"
}

def main():
    # Read sentences
    with open('/tmp/yt_b3/sentences_bai_52.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    sentences = data['sentences']
    print(f"Total sentences: {len(sentences)}")
    
    # Generate HTML
    html_parts = []
    
    # Header
    html_parts.append('''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bài 52 — クリスマスについて話そう！ Japanese Listening Practice N3・N2レベル【中級】Ep.753</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&family=JetBrains+Mono:wght@400;600&family=Noto+Sans+JP:wght@400;500;700&family=Noto+Serif+JP:wght@500;700&display=swap">
<style>
:root {
  color-scheme: light;
  --bg: #f3f5f7;
  --paper: #ffffff;
  --paper-2: #f7f9fb;
  --ink: #18222f;
  --muted: #5a6879;
  --line: #dde3ea;
  --accent: #0e6f66;
  --accent-2: #0b5a53;
  --accent-soft: #e4f2f0;
  --amber: #a45806;
  --amber-soft: #fdf3e3;
  --red: #a4262c;
  --red-soft: #fbeceb;
  --green: #1f6a43;
  --green-soft: #e7f4ec;
  --purple: #5b4bbd;
  --purple-soft: #ece9fb;
  --hl: #fff4c8;
  --hl-line: #e8c65a;
  --radius: 12px;
  --shadow: 0 1px 2px rgba(16, 24, 40, .06), 0 10px 24px rgba(16, 24, 40, .06);
  --mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
  --jp: "Noto Sans JP", "Hiragino Sans", "Yu Gothic", sans-serif;
}
@media (prefers-color-scheme: dark) {
  :root {
    color-scheme: dark;
    --bg: #0d1218;
    --paper: #151c25;
    --paper-2: #1b2430;
    --ink: #e8eef5;
    --muted: #9aa8b8;
    --line: #2a3645;
    --accent: #4fb8ad;
    --accent-2: #7cd4ca;
    --accent-soft: #17312e;
    --amber: #e6ab5c;
    --amber-soft: #33270f;
    --red: #f08a86;
    --red-soft: #3a1c1b;
    --green: #79cc9c;
    --green-soft: #183124;
    --purple: #a99cf5;
    --purple-soft: #26214a;
    --hl: #4a4216;
    --hl-line: #a58b2e;
    --shadow: 0 1px 2px rgba(0, 0, 0, .4), 0 10px 24px rgba(0, 0, 0, .35);
  }
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: "Be Vietnam Pro", "Segoe UI", system-ui, -apple-system, sans-serif;
  font-size: 16px;
  line-height: 1.72;
}
.page { max-width: 960px; margin: 0 auto; padding: 28px 22px 80px; }
.hero {
  background: linear-gradient(135deg, var(--accent-2), var(--accent) 55%, #2a8f84);
  color: #fff; border-radius: 18px; padding: 34px 34px 28px;
  box-shadow: var(--shadow); margin-bottom: 24px;
}
.hero .eyebrow { font-family: "Space Grotesk", sans-serif; text-transform: uppercase; letter-spacing: .12em; font-size: 12px; opacity: .85; margin-bottom: 8px; }
.hero h1 { font-family: "Space Grotesk", sans-serif; font-size: 34px; line-height: 1.2; margin: 0 0 10px; }
.hero p.lead { margin: 0; font-size: 17px; opacity: .94; max-width: 760px; }
.hero .badge-level { display: inline-block; background: rgba(255,255,255,.2); border: 1px solid rgba(255,255,255,.45); border-radius: 999px; padding: 3px 12px; font-size: 12.5px; font-weight: 700; margin-bottom: 10px; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 18px; }
.chip { background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.28); border-radius: 999px; padding: 4px 12px; font-size: 12.5px; font-weight: 600; }
.card { background: var(--paper); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow); padding: 26px 30px; margin: 18px 0; }
h2 { font-family: "Space Grotesk", sans-serif; font-size: 25px; margin: 6px 0 14px; display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap; }
h2 .num { font-family: var(--mono); font-size: 13px; background: var(--accent); color: #fff; border-radius: 8px; padding: 3px 9px; }
p { margin: 10px 0; }
a { color: var(--accent); }
strong { font-weight: 700; }
ul { margin: 8px 0 12px; padding-left: 24px; }
li { margin: 4px 0; }
.small { font-size: 13.5px; color: var(--muted); }
.callout { border-radius: 10px; padding: 14px 16px; margin: 14px 0; border: 1px solid var(--line); border-left-width: 4px; background: var(--paper-2); }
.callout .ct { font-weight: 700; margin-bottom: 4px; }
.callout.good { border-left-color: var(--green); background: var(--green-soft); }
table.data { width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 14.2px; }
table.data th { text-align: left; background: var(--paper-2); border-bottom: 2px solid var(--line); padding: 8px 10px; font-size: 13px; }
table.data td { border-bottom: 1px solid var(--line); padding: 7px 10px; vertical-align: top; }
table.data tr:last-child td { border-bottom: 0; }
table.data td.hv { color: var(--purple); font-weight: 600; white-space: nowrap; }
.checklist { list-style: none; padding-left: 0; }
.checklist li::before { content: "☐ "; color: var(--muted); }
footer.end { text-align: center; color: var(--muted); font-size: 13px; margin-top: 30px; }
.jp { font-family: var(--jp); }
ruby { ruby-align: center; }
rt { font-family: var(--jp); font-size: .55em; color: var(--muted); font-weight: 500; user-select: none; }
.romaji { font-family: var(--mono); font-style: italic; font-size: .9em; color: var(--muted); letter-spacing: .04em; }
.line-block { background: var(--paper-2); border: 1px solid var(--line); border-left: 4px solid var(--accent); border-radius: 10px; padding: 14px 18px; margin: 12px 0; }
.line-block .line-tag { font-family: var(--mono); font-size: 11.5px; font-weight: 700; color: var(--accent); text-transform: uppercase; letter-spacing: .06em; }
.line-block .ja { font-family: var(--jp); font-size: 1.18em; line-height: 2.05; margin: 6px 0 2px; }
.line-block .ro { margin: 2px 0; }
.line-block .vi { font-size: 14.5px; color: var(--muted); margin: 4px 0 0; }
.question { border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; margin: 14px 0; background: var(--paper-2); }
.question .q-no { font-family: var(--mono); font-size: 12px; font-weight: 700; background: var(--accent); color: #fff; border-radius: 7px; padding: 2px 9px; margin-right: 8px; }
.question .q-text { font-weight: 600; margin-bottom: 8px; }
.choices { list-style: none; margin: 8px 0 0; padding: 0; }
.choices li { display: flex; gap: 10px; padding: 7px 10px; border: 1px solid var(--line); border-radius: 8px; background: var(--paper); margin: 6px 0; }
.choices li .opt { font-family: var(--mono); font-weight: 700; color: var(--accent); flex: 0 0 auto; }
.choices li .jp { font-size: 1.02em; }
.blank { display: inline-block; min-width: 90px; border-bottom: 2px dashed var(--accent); text-align: center; font-family: var(--jp); padding: 0 6px; }
details.answer { margin-top: 8px; }
details.answer summary { cursor: pointer; font-weight: 600; font-size: 13.5px; color: var(--accent); background: var(--accent-soft); border: 1px solid var(--accent); border-radius: 8px; padding: 6px 12px; display: inline-block; list-style: none; }
details.answer summary::-webkit-details-marker { display: none; }
details.answer summary::before { content: "▸ "; }
details.answer[open] summary::before { content: "▾ "; }
details.answer .body { border-left: 3px solid var(--accent); background: var(--paper); border-radius: 0 8px 8px 0; padding: 10px 14px; margin-top: 8px; }
details.answer .body .correct { color: var(--green); font-weight: 700; }
.pager { display: flex; justify-content: center; gap: 14px; margin-top: 26px; flex-wrap: wrap; }
.pager a { text-decoration: none; background: var(--paper); border: 1px solid var(--line); border-radius: 12px; box-shadow: var(--shadow); padding: 14px 18px; color: var(--ink); text-align: center; }
.pager a:hover { border-color: var(--accent); }
.pager a .dir { font-size: 11.5px; text-transform: uppercase; letter-spacing: .1em; color: var(--muted); }
.pager a .ttl { font-weight: 600; color: var(--accent); display: block; margin-top: 2px; }
.play-btn { display:inline-flex; align-items:center; justify-content:center; width:30px; height:30px; margin-left:8px; border:none; border-radius:50%; background:var(--accent); color:#fff; font-size:13px; cursor:pointer; vertical-align:middle; }
.grammar-card { border: 1px solid var(--line); border-radius: 12px; background: var(--paper-2); padding: 18px 20px; margin: 14px 0; }
.grammar-card .pattern { font-family: var(--jp); font-size: 1.15em; font-weight: 700; color: var(--accent); background: var(--accent-soft); border: 1px solid var(--accent); border-radius: 8px; display: inline-block; padding: 4px 12px; margin-bottom: 8px; }
.grammar-card .example { background: var(--paper); border: 1px solid var(--line); border-radius: 8px; padding: 10px 14px; margin: 8px 0; }
.grammar-card .example .ja { font-family: var(--jp); font-size: 1.08em; }
.grammar-card .example .vi { font-size: 13.5px; color: var(--muted); }
.grammar-note { margin: 8px 0 0 0; padding: 10px 14px; background: #fff8e1; border-left: 3px solid #ffa726; border-radius: 6px; font-size: 13.5px; line-height: 1.6; }
.grammar-note strong { color: #e65100; font-weight: 600; }
</style>
</head>
<body>
<div class="page">
''')
    
    # Hero
    html_parts.append('''
<header class="hero">
<div class="eyebrow">Japanese Podcast · Bài 52 · 198 cues · Christmas in Australia</div>
<span class="badge-level">🎓 N2 — 198 khối · 198 câu</span>
<h1>Bài 52 — クリスマスについて話そう！</h1>
<p class="lead">Podcast <span class="jp">Bite Size Japanese</span> của <span class="jp">レイラ</span>: so sánh Giáng sinh Nhật–Úc, kỷ niệm thời thơ ấu, phim & nhạc Giáng sinh, và cách gia đình chồng ăn mừng — ôn ngữ pháp <span class="jp">〜て嬉しい/〜ている/〜ば</span> ngay trong câu thật.</p>
<div class="chips">
<span class="chip">Cue range: <strong>1–198</strong> (198 câu)</span>
<span class="chip">Thời lượng: <strong>25:54</strong> (0:00 → 25:54)</span>
<span class="chip">🔊 Audio s0001–s0198 — mỗi khối 1 nút ▶</span>
<span class="chip">📖 Thứ tự đọc: JA (có furigana) → romaji → nghĩa VI</span>
</div>
</header>
''')
    
    # Section 01
    html_parts.append('''
<section class="card" id="s1">
<h2><span class="num">01</span> 1. Mục tiêu bài học</h2>
<ul class="checklist">
<li>Nghe–đọc được <strong>198 câu (198 khối)</strong> của podcast về Giáng sinh: so sánh Nhật–Úc, kỷ niệm, phim, nhạc, và cách ăn mừng — nghe audio thật rồi tự đọc lại theo romaji.</li>
<li>Ghi nhớ <strong>12 từ vựng</strong> quanh chủ đề Giáng sinh & văn hóa: <span class="jp">クリスマス・プレゼント・イルミネーション・マーケット・ディナー・ロースト・ターキー・ケーキ…</span></li>
<li>Nắm <strong>3 mẫu câu</strong> xuất hiện thật trong đoạn này: <span class="jp">〜て嬉しい</span> (vui vì...), <span class="jp">〜ている</span> (đang...), và <span class="jp">〜ば</span> (nếu...).</li>
</ul>
</section>
''')
    
    # Section 02 - all 198 sentences
    html_parts.append('''
<section class="card" id="s2">
''')
    
    over_45_count = 0
    for sent in sentences:
        idx = sent['idx']
        text = sent['text']
        
        # Generate ruby markup
        ruby_text = generate_ruby(text)
        
        # Generate romaji
        romaji = generate_romaji(text)
        
        # Get Vietnamese translation
        vi = vi_translations.get(idx, "Đang cập nhật")
        
        # Check length (strip ruby tags)
        plain_text = re.sub(r'<ruby>([^<]*)<rt>[^<]*</rt></ruby>', r'\1', ruby_text)
        plain_text = re.sub(r'<[^>]+>', '', plain_text)
        
        if len(plain_text) > 45:
            over_45_count += 1
        
        # Audio file
        audio_file = f"s{idx:04d}.mp3"
        
        # Build line block
        html_parts.append(f'''
<div class="line-block">
<span class="line-tag">Câu {idx} · cue {idx}</span>
<p class="ja jp">{ruby_text}<button class="play-btn" type="button" aria-label="Nghe audio câu này" onclick="playSeg(this,'{audio_file}')">▶</button></p>
<p class="ro romaji">{romaji}</p>
<p class="vi">{vi}</p>
</div>
''')
    
    html_parts.append('</section>\n')
    
    # Section 03 - Vocab
    html_parts.append('''
<section class="card" id="s3">
<h2><span class="num">03</span> 3. Từ vựng — Vocabulary (12 từ)</h2>
<p class="small">12 từ rút ra từ 198 câu của đoạn này.</p>
<table class="data">
<thead>
<tr><th style="width:16%">漢字 / Từ</th><th style="width:14%">Kana</th><th style="width:14%">Romaji</th><th style="width:18%">Hán Việt</th><th style="width:38%">Nghĩa VI</th></tr>
</thead>
<tbody>
<tr><td class="jp">祝う</td><td class="kana">いわう</td><td class="romaji">iwau</td><td class="hv">Chúc</td><td>Ăn mừng, chúc mừng (cue 4)</td></tr>
<tr><td class="jp">興味</td><td class="kana">きょうみ</td><td class="romaji">kyōmi</td><td class="hv">Hứng - Vị</td><td>Hứng thú, quan tâm (cue 5)</td></tr>
<tr><td class="jp">想像</td><td class="kana">そうぞう</td><td class="romaji">sōzō</td><td class="hv">Tưởng - Tượng</td><td>Tưởng tượng (cue 8)</td></tr>
<tr><td class="jp">信じる</td><td class="kana">しんじる</td><td class="romaji">shinjiru</td><td class="hv">Tín</td><td>Tin, tin tưởng (cue 17)</td></tr>
<tr><td class="jp">不思議</td><td class="kana">ふしぎ</td><td class="romaji">fushigi</td><td class="hv">Bất - Tư - Nghị</td><td>Kỳ diệu, bí ẩn (cue 25)</td></tr>
<tr><td class="jp">感動</td><td class="kana">かんどう</td><td class="romaji">kandō</td><td class="hv">Cảm - Động</td><td>Cảm động (cue 46)</td></tr>
<tr><td class="jp">複雑</td><td class="kana">ふくざつ</td><td class="romaji">fukuzatsu</td><td class="hv">Phức - Tạp</td><td>Phức tạp (cue 50)</td></tr>
<tr><td class="jp">誇り</td><td class="kana">ほこり</td><td class="romaji">hokori</td><td class="hv">Khoá</td><td>Tự hào (cue 54)</td></tr>
<tr><td class="jp">招待</td><td class="kana">しょうたい</td><td class="romaji">shōtai</td><td class="hv">Chiêu - Đãi</td><td>Mời, chiêu đãi (cue 151)</td></tr>
<tr><td class="jp">罪悪感</td><td class="kana">ざいあくかん</td><td class="romaji">zaiakukan</td><td class="hv">Tội - Ác - Cảm</td><td>Cảm giác tội lỗi (cue 143)</td></tr>
<tr><td class="jp">刑務所</td><td class="kana">けいむしょ</td><td class="romaji">keimusho</td><td class="hv">Hình - Vụ - Sở</td><td>Nhà tù (cue 176)</td></tr>
<tr><td class="jp">雑談</td><td class="kana">ざつだん</td><td class="romaji">zatsudan</td><td class="hv">Tạp - Đàm</td><td>Tán gẫu, nói chuyện phiếm (cue 191)</td></tr>
</tbody>
</table>

<div class="grammar-note" style="margin-top:12px">
<strong>Hán Việt (漢越) — đọc theo Hán ngữ, tra từng chữ để nhớ gốc Hán:</strong><br>
<span class="jp">祝</span> = Chúc — <em>ăn mừng (祝う)</em> · <span class="jp">興味</span> = Hứng Vị — <em>hứng thú</em> · <span class="jp">想像</span> = Tưởng Tượng — <em>tưởng tượng</em> · <span class="jp">信</span> = Tín — <em>tin (信じる)</em><br>
<span class="jp">不思議</span> = Bất Tư Nghị — <em>kỳ diệu</em> · <span class="jp">感動</span> = Cảm Động — <em>cảm động</em> · <span class="jp">複雑</span> = Phức Tạp — <em>phức tạp</em> · <span class="jp">誇</span> = Khoá — <em>tự hào</em><br>
<span class="jp">招待</span> = Chiêu Đãi — <em>mời</em> · <span class="jp">罪</span> = Tội — <em>tội lỗi</em> · <span class="jp">悪</span> = Ác — <em>xấu, ác</em> · <span class="jp">刑</span> = Hình — <em>hình phạt</em> · <span class="jp">務</span> = Vụ — <em>công việc</em> · <span class="jp">所</span> = Sở — <em>nơi chốn</em><br>
<span class="jp">雑談</span> = Tạp Đàm — <em>tán gẫu</em> · <span class="jp">夜勤</span> = Dạ Cần — <em>ca đêm</em> · <span class="jp">連続</span> = Liên Tục — <em>liên tục</em> · <span class="jp">退屈</span> = Thoái Khuất — <em>buồn chán</em><br>
<span class="jp">滞在</span> = Trệ Tại — <em>lưu trú</em> · <span class="jp">両親</span> = Song Thân — <em>cha mẹ</em> · <span class="jp">家族</span> = Gia Tộc — <em>gia đình</em> · <span class="jp">料理</span> = Liêu Lý — <em>món ăn</em> · <span class="jp">野菜</span> = Dã Thái — <em>rau củ</em>
</div>
</section>
''')
    
    # Section 04 - Exercises
    html_parts.append('''
<section class="card" id="s4">
<h2><span class="num">04</span> 4. Bài tập — Exercises (5 câu)</h2>
<p class="small">Làm hết rồi mới bấm <em>Xem đáp án</em>.</p>

<div class="question">
<div class="q-text"><span class="q-no">B1</span> <strong>Điền kana:</strong> クリスマスをお〈 <span class="blank">&nbsp;</span> 〉いしますか？（いわう — ăn mừng）</div>
<ul class="choices">
<li><span class="opt">A.</span> <span class="jp">いわ</span></li>
<li><span class="opt">B.</span> <span class="jp">いわた</span></li>
<li><span class="opt">C.</span> <span class="jp">いは</span></li>
</ul>
<details class="answer"><summary>Xem đáp án</summary><div class="body">
<p class="correct">✅ Đáp án: A — いわ (iwa)</p>
<p><span class="jp">祝う</span> đọc <span class="kana">いわう</span>, nghĩa "ăn mừng". Mẫu: <span class="jp">〜をお祝いする</span></p>
</div></details>
</div>

<div class="question">
<div class="q-text"><span class="q-no">B2</span> <strong>Điền kana:</strong> サンタクロースって、いつまで〈 <span class="blank">&nbsp;</span> 〉じていましたか？（しんじる — tin）</div>
<ul class="choices">
<li><span class="opt">A.</span> <span class="jp">しん</span></li>
<li><span class="opt">B.</span> <span class="jp">しんじ</span></li>
<li><span class="opt">C.</span> <span class="jp">しんぶ</span></li>
</ul>
<details class="answer"><summary>Xem đáp án</summary><div class="body">
<p class="correct">✅ Đáp án: B — しんじ (shinji)</p>
<p><span class="jp">信じる</span> = tin. <span class="jp">〜ていました</span> = quá khứ tiếp diễn.</p>
</div></details>
</div>

<div class="question">
<div class="q-text"><span class="q-no">B3</span> <strong>Chọn nghĩa đúng:</strong> 私は日本から来たので、やっぱり、クリスマスがあつい。</div>
<ul class="choices">
<li><span class="opt">A.</span> Vì tôi đến từ Nhật nên Giáng sinh lạnh.</li>
<li><span class="opt">B.</span> Vì tôi đến từ Nhật nên Giáng sinh nóng.</li>
<li><span class="opt">C.</span> Tôi đến từ Nhật vào Giáng sinh.</li>
</ul>
<details class="answer"><summary>Xem đáp án</summary><div class="body">
<p class="correct">✅ Đáp án: B</p>
<p><span class="jp">日本から来たので</span> = "vì đến từ Nhật". <span class="jp">あつい</span> = "nóng".</p>
</div></details>
</div>

<div class="question">
<div class="q-text"><span class="q-no">B4</span> <strong>Chọn nghĩa đúng:</strong> みんながすごい楽しそうで、きれいなイルミネーションがあって。</div>
<ul class="choices">
<li><span class="opt">A.</span> Mọi người có vẻ rất vui, và có illumination đẹp.</li>
<li><span class="opt">B.</span> Mọi người rất buồn, và không có illumination.</li>
<li><span class="opt">C.</span> Mọi người đang làm việc, và có ánh sáng đẹp.</li>
</ul>
<details class="answer"><summary>Xem đáp án</summary><div class="body">
<p class="correct">✅ Đáp án: A</p>
<p><span class="jp">楽しそう</span> = "có vẻ vui". <span class="jp">きれいなイルミネーション</span> = "illumination đẹp".</p>
</div></details>
</div>

<div class="question">
<div class="q-text"><span class="q-no">B5</span> <strong>Chọn JA đúng:</strong> <em>"Kurisumasu ni natta toki wa, zehi irumineēshon to māketto o taiken shite mite kudasai."</em></div>
<ul class="choices">
<li><span class="opt">A.</span> <span class="jp">クリスマスの時に、ぜひイルミネーションとマーケットを体験してください。</span></li>
<li><span class="opt">B.</span> <span class="jp">クリスマスの日に、イルミネーションを見てください。</span></li>
<li><span class="opt">C.</span> <span class="jp">クリスマスマーケットに行ってください。</span></li>
</ul>
<details class="answer"><summary>Xem đáp án</summary><div class="body">
<p class="correct">✅ Đáp án: A</p>
<p><span class="jp">イルミネーション</span> = irumineēshon, <span class="jp">マーケット</span> = māketto, <span class="jp">体験</span> = taiken.</p>
</div></details>
</div>

<div class="callout good"><div class="ct">Bảng chấm nhanh</div><div class="cb">
<p>5/5 → chuyển sang bài tiếp · sai 1–2 → đọc lại mục 02 · sai ≥3 → ôn 12 từ vựng (mục 03).</p>
</div></div>
</section>
''')
    
    # Section 05 - Comprehension
    html_parts.append('''
<section class="card" id="s5">
<h2><span class="num">05</span> 5. Đoán hiểu — Comprehension (2 câu)</h2>
<p class="small">Trả lời theo nội dung 198 câu ở mục 02.</p>

<div class="question">
<div class="q-text"><span class="q-no">H1</span> レイラさん nói rằng khi còn nhỏ, cô ấy đã tin điều gì?</div>
<ul class="choices">
<li><span class="opt">A.</span> Ông già Noel có thật</li>
<li><span class="opt">B.</span> Tháp sắt đi bộ vào ban đêm</li>
<li><span class="opt">C.</span> Cả A và B đều đúng</li>
</ul>
<details class="answer"><summary>Xem đáp án</summary><div class="body">
<p class="correct">✅ Đáp án: C — Cả hai</p>
<p>Cue 17–20: tin ông già Noel. Cue 29–30: tin tháp sắt đi bộ.</p>
</div></details>
</div>

<div class="question">
<div class="q-text"><span class="q-no">H2</span> Ở Úc, quà Giáng sinh được đặt ở đâu?</div>
<ul class="choices">
<li><span class="opt">A.</span> Bên cạnh gối</li>
<li><span class="opt">B.</span> Dưới cây thông</li>
<li><span class="opt">C.</span> Trong phòng khách</li>
</ul>
<details class="answer"><summary>Xem đáp án</summary><div class="body">
<p class="correct">✅ Đáp án: B — Dưới cây thông</p>
<p>Cue 70–71: Nhật đặt bên cạnh gối, Úc đặt dưới cây thông.</p>
</div></details>
</div>

<div class="callout good"><div class="ct">Bảng chấm nhanh</div><div class="cb">
<p>2/2 → sang bài tiếp · sai → nghe lại cue tương ứng · sai cả 2 → đọc lại 198 khối (mục 02).</p>
</div></div>
</section>
''')
    
    # Section 06 - Grammar
    html_parts.append('''
<section class="card" id="s6">
<h2><span class="num">06</span> 6. Ngữ pháp — Grammar Notes</h2>

<div class="grammar-card">
<div class="pattern">〜て嬉しい（うれしい）</div>
<p class="small">Cảm thấy vui vì đã làm gì đó</p>
<div class="example">
<p class="ja">友達を招待できて、すごく嬉しい。</p>
<p class="vi">Tôi rất vui vì có thể mời bạn bè.</p>
</div>
<p class="small">Xuất hiện ở cue 160–161: <span class="jp">すごくうれしかった</span></p>
</div>

<div class="grammar-card">
<div class="pattern">〜ている（tiếp diễn / trạng thái）</div>
<p class="small">Đang làm gì đó / đang ở trạng thái nào đó</p>
<div class="example">
<p class="ja">今、オーストラリアは夏なので、30度以上になっている。</p>
<p class="vi">Bây giờ Úc đang là mùa hè, nhiệt độ đang trên 30 độ.</p>
</div>
<p class="small">Xuất hiện xuyên suốt: <span class="jp">泊まってる</span> (cue 59), <span class="jp">働いている</span> (cue 176)</p>
</div>

<div class="grammar-card">
<div class="pattern">〜ば（điều kiện）</div>
<p class="small">Nếu... thì...</p>
<div class="example">
<p class="ja">日本に行くことがあれば、ぜひ体験してみてください。</p>
<p class="vi">Nếu có dịp đến Nhật, hãy nhất định trải nghiệm nhé.</p>
</div>
<p class="small">Xuất hiện ở cue 133: <span class="jp">行くことがあれば</span></p>
</div>
</section>
''')
    
    # Footer
    html_parts.append('''
<nav class="pager">
<a class="home" href="https://nguyenluunhatminh02.github.io/japanese-vlog-lessons/"><span class="dir">📚 Về trang tổng quan</span><span class="ttl">Danh sách bài — Japanese Vlog</span></a>
</nav>
<footer class="end">Japanese Podcast · Bài 52 / 198 cues — クリスマスについて話そう！ · Notion-ready HTML</footer>
</div>
<script>
var _au=null;
function playSeg(btn,id){
  if(_au){_au.pause();document.querySelectorAll(".play-btn.playing").forEach(function(b){b.classList.remove("playing");b.textContent="▶";});}
  if(btn.classList.contains("playing")){_au=null;return;}
  _au=new Audio("audio/"+id);
  _au.onended=function(){btn.classList.remove("playing");btn.textContent="▶";};
  btn.classList.add("playing");btn.textContent="⏸";
  _au.play();
}
</script>
</body>
</html>
''')
    
    # Write
    output_path = '/home/kronosss2002/Desktop/AIBook/japanese_youtube_lessons/bai_52/index.html'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(''.join(html_parts))
    
    print(f"HTML written to: {output_path}")
    print(f"Total sentences: {len(sentences)}")
    print(f"Over 45 chars: {over_45_count}")

if __name__ == '__main__':
    main()