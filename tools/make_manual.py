# -*- coding: utf-8 -*-
"""視読録 使い方ガイド（実利用者向け PDF）

章ごとに「これ以上は分割しない」かたまりを作り、ページの切れ目が
かならず章の切れ目に来るようにしている。
そのうえで、下の DENSITY の数値で行間や余白を詰めて、
各ページの下に残る空白を小さくしている。

    py -3 tools/make_manual.py            通常どおり PDF を作る
    py -3 tools/make_manual.py --measure  章ごとの高さとページの空きを表示する
"""
import os
import sys

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Table, TableStyle, KeepTogether)

FONTS = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("JP",  os.path.join(FONTS, "meiryo.ttc"),  subfontIndex=0))
pdfmetrics.registerFont(TTFont("JPB", os.path.join(FONTS, "meiryob.ttc"), subfontIndex=0))
pdfmetrics.registerFontFamily("JP", normal="JP", bold="JPB", italic="JP", boldItalic="JPB")

# ---------- 詰め具合の調整箇所 ----------
BODY_SIZE, BODY_LEAD = 8.7, 13.3
CELL_SIZE, CELL_LEAD = 8.3, 12.7
H2_SIZE = 10.6
H2_BEFORE, H2_AFTER = 2.5, 1.5        # 見出しの前後の余白(mm)
PARA_AFTER = 1.25                     # 段落のあとの余白(mm)
TBL_PAD_V = 1.0                       # 表のセルの上下余白(mm)
TBL_AFTER = 1.7                       # 表のあとの余白(mm)
BOX_PAD_V = 0.9
BOX_AFTER = 1.6
MARGIN = 12.5 * mm
TOP_MARGIN, BOT_MARGIN = 11 * mm, 13 * mm

INK    = colors.HexColor("#1c2230")
MUTED  = colors.HexColor("#5f6880")
ACC    = colors.HexColor("#2f52c0")
ACCBG  = colors.HexColor("#eef2fd")
LINE   = colors.HexColor("#dde3f0")
HEADBG = colors.HexColor("#f3f6fc")
KEYBG  = colors.HexColor("#fafbff")
WARNBG = colors.HexColor("#fdf4ef")
WARNLN = colors.HexColor("#d4551f")
TIPBG  = colors.HexColor("#f1faf6")
TIPLN  = colors.HexColor("#0f9b68")
NOTEBG = colors.HexColor("#f7f9fc")
NOTELN = colors.HexColor("#7c8bb5")

PW, PH = A4
CW = PW - MARGIN * 2
FRAME_H = PH - TOP_MARGIN - BOT_MARGIN

body = ParagraphStyle("body", fontName="JP", fontSize=BODY_SIZE, leading=BODY_LEAD,
                      textColor=INK, spaceAfter=PARA_AFTER * mm)
lead = ParagraphStyle("lead", parent=body, fontSize=8.9, leading=14.2, textColor=MUTED)
h1 = ParagraphStyle("h1", fontName="JPB", fontSize=18, leading=23, textColor=INK)
h2t = ParagraphStyle("h2t", fontName="JPB", fontSize=H2_SIZE, leading=H2_SIZE * 1.45, textColor=ACC)
h3 = ParagraphStyle("h3", fontName="JPB", fontSize=9.6, leading=14.4,
                    textColor=colors.HexColor("#26305c"),
                    spaceBefore=2.6 * mm, spaceAfter=1.0 * mm)
cell = ParagraphStyle("cell", fontName="JP", fontSize=CELL_SIZE, leading=CELL_LEAD, textColor=INK)
cellk = ParagraphStyle("cellk", parent=cell, fontName="JPB",
                       textColor=colors.HexColor("#26305c"))
boxs = ParagraphStyle("boxs", fontName="JP", fontSize=CELL_SIZE, leading=CELL_LEAD + 0.3,
                      textColor=INK)
boxt = ParagraphStyle("boxt", parent=boxs, fontName="JPB")
urls = ParagraphStyle("urls", fontName="JPB", fontSize=10.2, leading=15, textColor=ACC)

# 章を組み立てるための入れ物
sections = []          # [(見出し, [flowable, ...]), ...]
_cur = None


def new_section(name):
    global _cur
    _cur = []
    sections.append((name, _cur))


def add(f):
    _cur.append(f)


def P(t, st=body):
    return Paragraph(t, st)


def H2(text):
    t = Table([[P(text, h2t)]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ACCBG),
        ("LINEBEFORE", (0, 0), (0, -1), 1.6, ACC),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.2 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5 * mm),
    ]))
    add(t)
    add(Spacer(1, H2_AFTER * mm))


def TBL(rows, header=None, key_w=34 * mm):
    data = []
    if header:
        data.append([P(header[0], cellk), P(header[1], cellk)])
    for k, v in rows:
        data.append([P(k, cellk), P(v, cell)])
    t = Table(data, colWidths=[key_w, CW - key_w])
    st = [
        ("GRID", (0, 0), (-1, -1), 0.5, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (0, -1), KEYBG),
        ("LEFTPADDING", (0, 0), (-1, -1), 2.2 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2.2 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), TBL_PAD_V * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), TBL_PAD_V * mm),
    ]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), HEADBG))
    t.setStyle(TableStyle(st))
    add(t)
    add(Spacer(1, TBL_AFTER * mm))


def BOX(title, text, kind="note"):
    bg, ln = {"note": (NOTEBG, NOTELN), "warn": (WARNBG, WARNLN), "tip": (TIPBG, TIPLN)}[kind]
    inner = []
    if title:
        inner.append([P(title, boxt)])
    inner.append([P(text, boxs)])
    t = Table(inner, colWidths=[CW - 6 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 1.4, ln),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.2 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3.2 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), BOX_PAD_V * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), BOX_PAD_V * mm),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    add(Spacer(1, 0.8 * mm))
    add(t)
    add(Spacer(1, BOX_AFTER * mm))


def STEPS(items):
    data = []
    for i, s in enumerate(items, 1):
        num = Table([[P(str(i), ParagraphStyle("n", fontName="JPB", fontSize=8.4,
                                               leading=10.6, textColor=colors.white,
                                               alignment=1))]],
                    colWidths=[5.2 * mm], rowHeights=[5.2 * mm])
        num.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), ACC),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ("ROUNDEDCORNERS", [2.6 * mm] * 4),
        ]))
        data.append([num, P(s, cell)])
    t = Table(data, colWidths=[7.4 * mm, CW - 7.4 * mm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 1 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), 0.7 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0.7 * mm),
    ]))
    add(t)
    add(Spacer(1, 2.2 * mm))


def BULLETS(items):
    data = [[P("・", cell), P(s, cell)] for s in items]
    t = Table(data, colWidths=[4.2 * mm, CW - 4.2 * mm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0.4 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0.4 * mm),
    ]))
    add(t)
    add(Spacer(1, 2.2 * mm))


# ==================== 表紙 ====================
new_section("表紙")
cover = Table([
    [P("視読録　使い方ガイド", h1)],
    [P("アニメ・映画・地上波の番組と本を「予定」「いつか」「見た・読んだ」に分けて置いておき、"
       "見たり読んだりしたあとの<b>感想</b>や、気になって<b>調べたこと（出典つき）</b>を書き残しておくための記録帳です。"
       "本はバーコードを読み取るだけで<b>蔵書</b>としても管理できます。<br/>"
       "点数や星で作品を評価するしくみはありません。感じたこと・分かったことを、言葉のまま残す場所です。", lead)],
    [P("https://kuru77.github.io/shidokuroku/", urls)],
    [P("インストールは不要です。スマホ・パソコンどちらのブラウザでも、上の住所を開けばすぐ使えます。",
       ParagraphStyle("cn", parent=lead, fontSize=8.3, leading=12.6))],
], colWidths=[CW])
cover.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fafbff")),
    ("BOX", (0, 0), (-1, -1), 0.6, LINE),
    ("LINEABOVE", (0, 0), (-1, 0), 2.6, ACC),
    ("LEFTPADDING", (0, 0), (-1, -1), 5.4 * mm),
    ("RIGHTPADDING", (0, 0), (-1, -1), 5.4 * mm),
    ("TOPPADDING", (0, 0), (0, 0), 4.2 * mm),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 1.3 * mm),
    ("TOPPADDING", (0, 1), (-1, -1), 1.0 * mm),
    ("BOTTOMPADDING", (0, -1), (-1, -1), 4.2 * mm),
]))
add(cover)
add(Spacer(1, H2_BEFORE * mm))

# ==================== 1 ====================
new_section("1 画面の見かた")
H2("1.　画面の見かた")
add(P("いちばん上の4つのタイル（<b>配信サービス・端末間の同期・お知らせ・設定とデータ</b>）は、押すとその設定が下にひらきます。"
      "その下に「取り込み」「手入力（押すとひらく）」、そして一覧が並びます。最初に映像作品と書籍のどちらを開くかは「設定・データ」で決められます。"
      "一覧はまず<b>［映像作品］［書籍］</b>で大きく分かれ、映像作品の中はつぎの6つのタブに分かれています。"))
TBL([
    ("お気に入り", "カード右上のしおりの印をつけたもの。<b>見た・読んだものにもつけられます</b>。"),
    ("予定", "放送日・公開日が決まっているもの。日付が近い順に並び、「今日！」「あと5日」が出ます。"),
    ("いつか", "日付は未定だけれど、いつか見たい・読みたいもの。"),
    ("見た", "見終わったもの。見た日を残せます。"),
    ("記録あり ／ すべて", "感想や調べたことを書いたもの（最近書いた順） ／ ぜんぶ。"),
], header=("タブ", "入っているもの"), key_w=34 * mm)
add(P("書籍の一覧は<b>表紙を並べた表示</b>です（押すと記録の画面）。検索欄の右のボタンで<b>1列・2列・3列</b>にも切り替えられます。"
      "書籍ではタブの代わりに<b>まとめ窓</b>で絞ります。<b>［すべての本］［蔵書］［検討中］</b>（第7章）と、"
      "<b>［すべて・未読・読書中・読了・お気に入り・発売予定・記録あり］</b>を組み合わせて「蔵書の中のお気に入り」のようにも見られます。"))

# ==================== 2 ====================
new_section("2 作品・本を追加する")
H2("2.　作品・本を追加する")
add(P("<b>方法A　タイトル・書名で検索して取り込む（おすすめ）</b>", h3))
STEPS([
    "「作品（映像・書籍）を取り込む」に名前を入れます。［書籍］を見ているときは、検索先が自動で<b>「本（書名・ISBN）」</b>になります。",
    "［取り込む］を押すと候補が出るので、目的のものを押します。",
    "手入力の欄がひらき、放送日・公開日・著者・出版社などが自動で入ります。たしかめて［追加する］を押します。",
])
add(P("<b>方法B　URL・ISBN を貼り付けて取り込む</b>", h3))
add(P("つぎのものを同じ欄に貼ると、検索せずに直接読み込めます。<b>本はバーコードの読み取りでも登録できます（第7章）</b>。"))
TBL([
    ("AniList / MyAnimeList", "https://anilist.co/anime/154587　　https://myanimelist.net/anime/52991"),
    ("Wikipedia / Wikidata", "https://ja.wikipedia.org/wiki/君の名は。　　https://www.wikidata.org/wiki/Q21697406"),
    ("本の ISBN", "9784167158057（裏表紙のバーコードの上の、978 から始まる13桁。ハイフンがあっても可）"),
    ("Amazon の本のページ", "https://www.amazon.co.jp/dp/4167158078（紙の本のみ）"),
], header=("貼れるもの", "例"), key_w=40 * mm)
BOX("これ以外の URL は貼っても読み込めません",
    "Filmarks や YouTube、作品の公式サイトなどには対応していません。発売前の新刊は ISBN を調べて貼ってください。", "warn")
add(P("<b>方法C　自分で入力する</b>", h3))
add(P("「作品を手入力で追加する」（書籍では「本を手入力で追加する」）を押すと欄がひらきます。"
      "タイトルを書いて［追加する］を押すだけでも登録できます。"))

# ==================== 3 ====================
new_section("3 種類ごとに記録できること")
H2("3.　種類ごとに記録できること")
add(P("「種類」を選ぶと、その種類に合った入力欄に切り替わります。"))
TBL([
    ("映画", "<b>公開日</b>。取り込むと日本での公開日が入り、上映時間や監督はメモ欄に入ります。"),
    ("アニメ", "<b>全何期あって、何期まで見たか</b>と話数。カードに進みぐあいのバーが出ます。"),
    ("地上波", "放送日・放送開始時刻・放送局。"),
    ("本", "<b>著者・出版社・発行年月・ISBN・ページ数</b>と、発売前の本なら<b>発売日</b>。"
          "漫画など続きものは<b>全何巻・何巻まで読んだか</b>も残せます。"
          "予約した本は<b>「予約・注文している」</b>にチェックし（予約先も書けます）、保存したあと出てくる"
          "［カレンダーに入れる］で、発売日をそのままカレンダーに入れられます。"),
], header=("種類", "記録できること"), key_w=22 * mm)
add(P("アニメの期・本の巻は、カードの［+1期］［+1巻］で1つずつ進められます。"
      "押しまちがえたら［−1期］［−1巻］で戻せます。取り込んだ「全何期」が実際とずれていたら［編集］から直してください。"))

# ==================== 4 ====================
new_section("4 感想・調べたことを書く")
H2("4.　感想・調べたことを書く")
add(P("見たり読んだりしたあとの感想と、それをきっかけに調べたことを、作品・本ごとに何件でも書きためられます。"))
STEPS([
    "作品・本のカードの［記録］を押すと、その作品の記録の画面がひらきます。",
    "［＋ 感想を書く］か［＋ 調べたことを書く］を押します。上の切り替えで行き来でき、<b>両方書いて保存すると別々の記録</b>になります。",
    "日付と、どこまで見た・読んだ時点か（調べたことなら、きっかけの場面）を入れ、本文を書きます。"
    "文字を選んで上のボタンを押すと、<b>太字・下線・マーカー</b>が付き、<b>小見出し・箇条書き・番号・引用</b>は行ごとに付きます。",
    "調べたことには<b>出典</b>を残します。種類（本・論文や記事・ウェブ・映像や番組・その他）を選び、"
    "書名や著者、ページ、URL、引用・要点などを入れます。本なら「書名・ISBN で探して自動入力」も使えます。"
    "出典は1件の記録に何件でも付けられます。",
    "［保存する］を押します。あとから［編集］で直したり、［削除］で消したりできます。",
])
BOX("点数・星・良い悪いをつける欄はありません",
    "このアプリは作品を採点するためのものではないので、評価の欄はあえて設けていません。"
    "感じたこと・分かったことを、言葉のまま残してください。", "tip")

# ==================== 5 ====================
new_section("5 出典の本とのあいだを行き来する")
H2("5.　出典の本とのあいだを行き来する")
add(P("出典に書いた本が、リストにも本として入っていると、両方がつながって<b>すぐに行き来できます</b>。"
      "ISBN か書名が同じなら、自動でつながります。"))
TBL([
    ("この本の記録へ", "記録の出典に出るボタン。押すと、その本の記録の画面に飛びます。"),
    ("この本を出典に<br/>している記録",
     "本の記録の画面の上に出る一覧。押すと、その本を出典にしている記録に飛び、該当の記録が光ります。"
     "カードにも「出典として○件」と出ます。"),
    ("＋ この本も記録する", "出典の本がまだリストにないときに出るボタン。押すと「いつか読みたい」に入って、つながります。"),
    ("← 戻る", "飛んだ先の画面の左上に出ます。押すと、飛ぶ前の記録に戻れます。"),
], header=("ボタン・表示", "はたらき"), key_w=38 * mm)
add(P("つながる相手を自分で選びたいとき・つなぎたくないときは、出典の「リストの本・作品とのつながり」で選べます。"
      "出典の種類を「映像・番組」にすれば、リストのアニメや映画ともつなげられます。"))

# ==================== 6 ====================
new_section("6 さがす・しぼりこむ")
H2("6.　さがす・しぼりこむ")
BULLETS([
    "一覧の上の検索欄に文字を入れると、<b>タイトル・著者・メモ・記録の中身（出典もふくむ）</b>から探せます。",
    "となりの「すべての種類」を切り替えると、本だけ・アニメだけなどを表示できます。",
    "どちらも今ひらいているタブ（書籍ではまとめ窓の絞り込み）の中だけではたらきます。全部から探したいときは「すべて」でどうぞ。",
])

# ==================== 蔵書 ====================
new_section("6 蔵書を管理する")
H2("7.　蔵書を管理する")
add(P("<b>バーコードで登録</b>　［バーコード］か、書籍の画面の右下の［スキャン］で、裏表紙の 978（雑誌は 491）で始まるバーコードを枠に合わせます。"
      "書名・著者・表紙・ページ数・定価が入った確認画面で、登録先（蔵書・検討中・読みたい）と置き場所・ジャンルを選んで［登録する］。"
      "<b>連続登録モード</b>なら読み取るたびに自動で登録します。カメラが使えないときは ISBN を手で入れられます。"))
add(P("本の記録の画面の「蔵書・購入」欄で、持っているか（<b>蔵書・検討中・持っていない</b>）を切り替えます。"
      "書籍の一覧の上の<b>まとめ窓</b>（すべての本／蔵書／検討中）で切り替え、［蔵書］では置き場所でも絞り込めます。"
      "ジャンル・KU の絞り込み、［⟳ 更新］［⚙ 管理］もまとめ窓の中、検索と列の切り替えはそのすぐ下にあります。"))
TBL([
    ("置き場所・ジャンル", "どこにある本かと、自分で作るジャンル（1冊に3つ。「自然科学 › 生物学」のように4層まで下に作れる）。［管理］で追加・変更・並べ替え。"),
    ("読書の記録", "日付と「何ページまで読んだか」を記録すると、進み具合のバーが出ます。［読了］は「読んだ」と同じです。"),
    ("定価・カート", "定価は自動で調べます（手入力も可）。検討中の本は［カートに入れる］で、右下のカートのボタンから合計の目安が見られます。"),
    ("Kindle Unlimited", "［読み放題で探す］で確かめ、読める／読めないを記録。「KU」で絞り込めます。"),
    ("まとめて更新", "［更新］で、書名や表紙・定価が欠けている本をまとめて調べ直します。"),
    ("並び方", "「並び」で<b>登録した順</b>（新しい順・古い順）・<b>五十音順</b>・<b>分野順</b>（ジャンルごと）・自分で並べた順（長押しで並べ替え）を選べます。"
               "検討中から蔵書に移した本は、蔵書に入れた日が登録日になります。"),
    ("共有", "［この本を友だちに共有］で、書名とリンクを送れます。"),
], key_w=32 * mm)

# ==================== 6 ====================
new_section("7 リストのあいだで動かす")
H2("8.　リストのあいだで動かす")
add(P("カードの下（パソコンでは右がわ）のボタンで、あとから自由に動かせます。"))
TBL([
    ("見た ／ 読んだ", "「見た・読んだ」に移します（その日の日付が入ります）。戻すときは［また見たい］［また読みたい］。"),
    ("予定へ", "「いつか」のものを「予定」に移します。日付は［編集］から入れてください。"),
    ("カレンダーへ", "日付が先の「予定」に出ます。その1件だけを、Google カレンダーや FirstSeed などに入れます。"),
    ("編集 ／ 削除", "内容をフォームに呼び出して直します ／ 消します（書いた記録もいっしょに消えます）。"),
], header=("ボタン", "はたらき"), key_w=38 * mm)
add(P("日付が過ぎたものは「予定」タブの下のほうに「公開・放送・発売済み」としてまとまります。"))

# ==================== 7 ====================
new_section("8 配信サービス・図書館のボタン")
H2("9.　配信サービス・図書館のボタン")
add(P("作品カードから、その作品を配信しているサービスへ直接とべます。"
      "画面上部の「使っている配信サービスを選ぶ」で、<b>契約しているサービスだけを選んでおいてください</b>"
      "（Prime Video ／ Netflix ／ Hulu ／ Disney+ ／ U-NEXT ／ TVer ／ NHK+）。"
      "<b>▶</b> は視聴ページに直接、<b>虫めがね</b>はそのサービスの中で作品名を検索します。"
      "本のカードには、近くの図書館の蔵書を探せる［図書館で探す］（カーリル）が出ます。"
))

# ==================== 9 ====================
new_section("9 データの保存とバックアップ")
H2("10.　データの保存・引き継ぎ")
add(P("登録した内容と記録は<b>お使いのブラウザの中に保存され</b>、開発者のサーバーには送られません。"
      "同期（第11章）を使わない場合は、つぎの点にご注意ください。"))
TBL([
    ("端末・ブラウザ<br/>ごとに別", "スマホで書いた記録はパソコンに、Chrome で入れたものは Safari には出てきません。同期を使えばそろいます。"),
    ("消えることがある", "ブラウザの閲覧データ（キャッシュや Cookie）を消すと、いっしょに消えることがあります。"),
], key_w=32 * mm)
BOX("ときどきバックアップをとってください",
    "「設定・データ」のタイルの［書き出し］でファイルが1つ保存されます（蔵書・記録もふくみます）。"
    "戻すときは［読み込み］でそのファイルをえらぶと、今あるリストに<b>足し合わされ</b>ます。", "warn")
add(P("<b>前のアプリから引き継ぐ</b>　［読み込み］では、前のアプリ<b>視読録リスト</b>と<b>マイ本棚</b>で書き出したファイルもそのまま読めます。"
      "同じ本は1冊にまとめ、蔵書の情報と感想・調べたことの両方を残します。何度読み込んでも二重にはなりません。"
      "同じ端末で前のアプリを使っていたなら、「設定・データ」の［この端末の〜を取り込む］でファイルなしに取り込めます。"))

# ==================== 10 ====================
new_section("10 同期と通知")
H2("11.　ほかの端末と同期する・公開日や発売日を知らせてもらう")
TBL([
    ("端末間の同期",
     "「端末間の同期」で <b>Google でログイン</b>すると、パソコン・iPad・iPhone で同じリスト・蔵書・記録・置き場所・ジャンルを使えます。"
     "ほかの端末でも同じアカウントでログインしてください。データはあなたの Google ドライブの、"
     "このアプリ専用の場所に保存されます（開発者は見られません）。別々の端末で書いた記録は、両方とも残ります。"),
    ("お知らせ",
     "「公開日・放送日・発売日を知らせる」で何日前・何時に知らせるかを選び、送り先のカレンダーを決めます。"
     "<b>Google カレンダー</b>は、［カレンダーへ］で内容の入った登録画面が開きます。つなぐと、1タップでお知らせつきで入ります。"
     "<b>ほかのカレンダー</b>（FirstSeed など）は、スマホでは共有シートから、パソコンでは保存したファイルから取り込みます。"),
], key_w=30 * mm)

# ==================== 流れ ====================
new_section("よくある使い方の流れ")
H2("12.　よくある使い方の流れ")
TBL([
    ("本を買った", "［スキャン］で読み取って「蔵書」に。検討中に入れていた本なら、記録の画面で［蔵書］に切り替えて置き場所を選ぶ。"),
    ("読み進めた", "記録の画面の「読書の記録」に、何ページまで読んだかを入れる。読み終えたら［読了］か、カードの［読んだ］。"),
    ("見た・読んだ", "カードの［見た］［読んだ］を押してから［記録］→［＋ 感想を書く］。どこまで見た・読んだ時点かも残せる。"),
    ("気になって調べた", "［＋ 調べたことを書く］に分かったことと出典を書く。出典の本は「＋ この本も記録する」で蔵書や読みたい本に。"),
    ("新刊を予約した", "本を「発売予定」に入れて「予約・注文している」にチェック。保存後の［カレンダーに入れる］で発売日をカレンダーへ。"),
], header=("こんなとき", "すること"), key_w=30 * mm)

# ==================== 11 ====================
new_section("11 困ったときは")
H2("13.　困ったときは")
TBL([
    ("作品が検索で<br/>出てこない",
     "題名の一部だけや、「日本のいちばん長い日 2015」のように公開年を足した形で試してください。それでも無ければ、結果の下の［この題名で手入力する］が使えます。"),
    ("映画をもっと<br/>探せるようにしたい",
     "映画データベース TMDB の無料のキーを取り、「設定・データ」に貼ると検索先に加わります（取り方もそこに書いてあります）。キーはその端末だけに保存され、書き出しや同期には入りません。"),
    ("本が検索で<br/>出てこない",
     "書名の一部だけで試すか、ISBN を貼ってください。図書館などのデータが混みあっていると、"
     "一時的に出ないことがあります。少し待ってからもう一度どうぞ。"),
    ("取り込みに<br/>失敗する",
     "取り込みは外部のデータを読みに行くため、通信できないと使えません。"
     "<b>それ以外（記録を書くことも）は通信がなくても使えます</b>。"),
    ("カメラが<br/>使えない",
     "ブラウザにカメラの使用を許可してください（https で開いているときだけ使えます）。明るい場所で、バーコードを枠いっぱいに。"
     "読めないときは「ISBN を手で入れる」を使ってください。"),
    ("引き継いだ本が<br/>2冊になった",
     "ISBN が違う版（文庫と単行本など）は別の本として残ります。いらないほうを［削除］してください。"),
    ("同期で再ログイン<br/>と出る",
     "ログインの有効期限は約1時間です。［今すぐ同期］を押すと取り直します。LINE などのアプリ内ブラウザではログインできないので、Safari や Chrome で開いてください。"),
    ("全部<br/>消えてしまった",
     "ブラウザの閲覧データを消したか、べつの端末・べつのブラウザでひらいている可能性があります。"
     "バックアップのファイルがあれば［読み込み］から戻せます。"),
], header=("こまりごと", "対処"), key_w=30 * mm)
BOX("ホーム画面に置いておくと便利です",
    "スマホのブラウザのメニューから「ホーム画面に追加」をえらんでおくと、ふつうのアプリのように1タップでひらけます。", "tip")


# ==================== 組み立て ====================
def section_height(flowables):
    """段落スタイルの前後の空き（spaceBefore / spaceAfter）も数える。
    連続する空きは大きいほうだけが効くので、reportlab と同じ数え方にする。"""
    h = 0.0
    prev_after = 0.0
    for f in flowables:
        try:
            before = f.getSpaceBefore()
        except Exception:
            before = 0.0
        h += max(prev_after, before)
        try:
            h += f.wrap(CW, FRAME_H)[1]
        except Exception:
            pass
        try:
            prev_after = f.getSpaceAfter()
        except Exception:
            prev_after = 0.0
    return h + prev_after


def build_story():
    """章ごとに分割不能のかたまりにして並べる"""
    out = []
    for i, (name, fl) in enumerate(sections):
        group = list(fl)
        if i > 0:
            group.insert(0, Spacer(1, H2_BEFORE * mm))
        out.append(KeepTogether(group))
    return out


def measure():
    print("枠の高さ: %.1fmm" % (FRAME_H / mm))
    used, page, pages = 0.0, 1, []
    for i, (name, fl) in enumerate(sections):
        h = section_height(fl) + (H2_BEFORE * mm if i > 0 else 0)
        if used + h > FRAME_H + 0.5:
            pages.append((page, used))
            page += 1
            used = 0.0
        used += h
        print("  p%d  %-28s %6.1fmm" % (page, name, h / mm))
    pages.append((page, used))
    print("---")
    for p, u in pages:
        print("  ページ%d  使用 %.1fmm  空き %.1fmm" % (p, u / mm, (FRAME_H - u) / mm))


def on_page(canv, doc):
    canv.saveState()
    canv.setFont("JP", 7.4)
    canv.setFillColor(colors.HexColor("#98a0b8"))
    canv.drawCentredString(PW / 2, 8 * mm,
                           "視読録 使い方ガイド　—　https://kuru77.github.io/shidokuroku/　—　%d" % doc.page)
    canv.setStrokeColor(colors.HexColor("#e6ebf5"))
    canv.setLineWidth(0.5)
    canv.line(MARGIN, 11.5 * mm, PW - MARGIN, 11.5 * mm)
    canv.restoreState()


def main():
    if "--measure" in sys.argv:
        measure()
        return
    _default = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "視読録_使い方ガイド.pdf")
    out_path = os.environ.get("OUT_PDF") or _default
    doc = BaseDocTemplate(out_path, pagesize=A4,
                          leftMargin=MARGIN, rightMargin=MARGIN,
                          topMargin=TOP_MARGIN, bottomMargin=BOT_MARGIN,
                          title="視読録 使い方ガイド", author="視読録",
                          subject="見た作品・読んだ本の感想と調べたことを残す記録帳アプリの使い方")
    frame = Frame(MARGIN, BOT_MARGIN, CW, FRAME_H, id="body",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=on_page)])
    doc.build(build_story())
    print("OK:", out_path)


if __name__ == "__main__":
    main()
