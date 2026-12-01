#!/usr/bin/env python3
"""Build 202611.html (monthly report, Nov 2026) from the production brief + verified CMC data.

Usage: python3 -I build_nov.py [出力先.html]   (環境変数 OCT_HTML で10月号HTMLの場所を指定できる)


Every sentence taken from section B of the brief is passed through V(), which asserts that the
sentence exists verbatim in the brief. Sentences that are changed on purpose (term glosses,
brief-internal references such as 'Dと表記') use G(base, shown), which records the deviation.
"""
import json, re, sys, html as H, datetime
from math import sqrt

import os
S = os.path.dirname(os.path.abspath(__file__))   # このスクリプトと同じフォルダ（brief_input.txt・cmc_all.json を置く）
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{S}/202611.html'
PUBLISH_DATE = '2026-12-01'   # column:date placeholder -- must be set to the real publication date
BRIEF = open(f'{S}/brief_input.txt', encoding='utf-8').read()
OCT = open(os.environ.get('OCT_HTML', '/home/user/std-yield-lab-autopost/public/column/reports/202610.html'), encoding='utf-8').read()   # CSSの取得元（公開済みの10月号）
CSS = OCT.split('<style>')[1].split('</style>')[0]
DEVIATIONS = []

def V(s):
    assert s in BRIEF, f'NOT VERBATIM IN BRIEF: {s[:60]}'
    return s

def G(base, shown, why):
    assert base in BRIEF, f'GLOSS BASE NOT IN BRIEF: {base[:60]}'
    DEVIATIONS.append((base, shown, why))
    return shown

M = '\u2212'
def GL(base, pairs, why):
    """verbatim brief sentence + small first-use glosses; records the deviation"""
    assert base in BRIEF, base[:60]
    out = base
    for o, n in pairs:
        assert o in out, (o, base[:40])
        out = out.replace(o, n, 1)
    DEVIATIONS.append((base, out, why))
    return out

def sg(v, nd=2, plus=True):
    if v > 0: return ('+' if plus else '') + f'{v:,.{nd}f}'
    if v < 0: return M + f'{abs(v):,.{nd}f}'
    return f'{v:,.{nd}f}'
def pc(v, nd=2): return sg(v, nd) + '%'
def f2(x): return f'{x:.2f}'

# ---------------------------------------------------------------- data
cmc = json.load(open(f'{S}/cmc_all.json'))
days = sorted(cmc)                       # 20261031 .. 20261130  (31 points)
assert len(days) == 31 and days[0] == '20261031' and days[-1] == '20261130'
dlab = lambda d: f'{int(d[4:6])}/{int(d[6:8])}'
btc = [cmc[d]['BTC'] for d in days]; eth = [cmc[d]['ETH'] for d in days]
ibtc = [v / btc[0] * 100 for v in btc]; ieth = [v / eth[0] * 100 for v in eth]
# cross-check against the brief's E table
for l in BRIEF.split('\n'):
    m = re.match(r'^(2026-1[01]-\d\d),([\d.]+),([\d.]+),', l)
    if m:
        d = m.group(1).replace('-', ''); i = days.index(d)
        assert abs(btc[i] - float(m.group(2))) < .005 and abs(eth[i] - float(m.group(3))) < .005, d
TOK = ['BTC', 'ETH', 'SOL', 'BNB', 'XRP']
a, z = cmc['20261031'], cmc['20261130']
chg = {k: (z[k] / a[k] - 1) * 100 for k in TOK}
def px(k, v): return f'{v:,.4f}' if k == 'XRP' else f'{v:,.2f}'

# ETF (brief section F)
etf = []
for l in BRIEF.split('\n'):
    m = re.match(r'^(2026-11-\d\d),(reported|partial|closed_thanksgiving|closed_weekend),([^,]*),([^,]*),([^,]*),([^,]*)$', l)
    if m:
        etf.append(dict(date=m.group(1), st=m.group(2), btc=float(m.group(3)) if m.group(3) else None,
                        eth=float(m.group(4)) if m.group(4) else None,
                        pbtc=float(m.group(5)) if m.group(5) else None, peth=float(m.group(6)) if m.group(6) else None))
assert len(etf) == 30
trade = [r for r in etf if r['st'] in ('reported', 'partial')]       # 20 US trading days (19 reported + 11/30)
rep = [r for r in etf if r['st'] == 'reported']
assert len(rep) == 19 and len(trade) == 20 and trade[-1]['st'] == 'partial'
sum_btc = round(sum(r['btc'] for r in rep), 1); sum_eth = round(sum(r['eth'] for r in rep), 1)
assert (sum_btc, sum_eth) == (-5780.1, -1356.8)
assert sum(r['btc'] < 0 for r in rep) == 17 and sum(r['eth'] < 0 for r in rep) == 17

# LP model (brief section D)
P0, P1, V0 = eth[0], eth[-1], 10000.0
def lp(w):
    lo, hi = P0 * (1 - w), P0 * (1 + w)
    L = V0 / (P0 * (1 / sqrt(P0) - 1 / sqrt(hi)) + sqrt(P0) - sqrt(lo))
    x0 = L * (1 / sqrt(P0) - 1 / sqrt(hi)); y0 = L * (sqrt(P0) - sqrt(lo))
    Pc = min(max(P1, lo), hi); x1 = L * (1 / sqrt(Pc) - 1 / sqrt(hi)); y1 = L * (sqrt(Pc) - sqrt(lo))
    vlp = x1 * P1 + y1; vh = x0 * P1 + y0
    below = [d for d in days[1:] if cmc[d]['ETH'] < lo]; above = [d for d in days[1:] if cmc[d]['ETH'] > hi]
    return dict(x0=x0, lo=lo, hi=hi, vlp=vlp, vh=vh, il=vlp - vh, ilp=(vlp / vh - 1) * 100, chg=(vlp / V0 - 1) * 100,
                nbelow=len(below), nabove=len(above), x1=x1, y1=y1)
LP = {w: lp(w) for w in (0.10, 0.18, 0.25)}
HOLD_ETH = V0 * P1 / P0; HOLD_55 = 5000 * P1 / P0 + 5000
assert [LP[w]['nbelow'] for w in LP] == [19, 17, 8] and all(LP[w]['nabove'] == 0 for w in LP)
assert all(LP[w]['y1'] == 0 for w in LP)   # all-ETH at month end

# ---------------------------------------------------------------- source list
SRC = {
 1: ('CoinMarketCap：2026年10月31日 Historical Snapshot', 'CoinMarketCap・10月31日', 'https://coinmarketcap.com/historical/20261031/'),
 2: ('CoinMarketCap：2026年11月30日 Historical Snapshot', 'CoinMarketCap・11月30日', 'https://coinmarketcap.com/historical/20261130/'),
 3: ('CoinMarketCap公式API資料：Listings HistoricalはUTC日末のスナップショット', 'CoinMarketCap公式API資料', 'https://coinmarketcap.com/api/documentation/pro-api-reference/cryptocurrency'),
 4: ('Farside Investors：Bitcoin ETF Flow – All Data（US$m）', 'Farside・BTC ETF', 'https://farside.co.uk/bitcoin-etf-flow-all-data/'),
 5: ('Farside Investors：Ethereum ETF Flow – All Data（US$m）', 'Farside・ETH ETF', 'https://farside.co.uk/ethereum-etf-flow-all-data/'),
 6: ('米労働統計局（BLS）：10月雇用統計、11月6日公表', 'BLS・10月雇用統計', 'https://www.bls.gov/news.release/archives/empsit_11062026.htm'),
 7: ('BLS：10月CPI、11月10日公表。総合・コア前年比は未公表', 'BLS・10月CPI', 'https://www.bls.gov/news.release/archives/cpi_11102026.htm'),
 8: ('FRB：10月27〜28日FOMC議事要旨', 'FRB・10月FOMC議事要旨', 'https://www.federalreserve.gov/monetarypolicy/fomcminutes20261028.htm'),
 9: ('FRB：上記議事要旨の11月18日14:00 EST公表案内', 'FRB・議事要旨の公表案内', 'https://www.federalreserve.gov/newsevents/pressreleases/monetary20261118a.htm'),
 10: ('米経済分析局（BEA）：10月個人所得・支出、11月25日公表', 'BEA・10月個人所得・支出', 'https://www.bea.gov/news/2026/personal-income-and-outlays-october-2026'),
 11: ('BEA：7〜9月期GDP第2次推計、11月25日公表', 'BEA・7〜9月期GDP第2次推計', 'https://www.bea.gov/news/2026/gdp-second-estimate-and-corporate-profits-3rd-quarter-2026'),
 12: ('MSCI：November 2026 Index Review（本文・PDF2ページ目に対象企業と実施日）', 'MSCI・11月の指数見直し', 'https://www.msci.com/downloads/web/msci-com/indexes/quarterly-index-review/insights-from-msci-november-2026-index-review.pdf'),
 13: ('AP通信：中間選挙の上下両院多数派に関する11月下旬の報道（公的確定結果の全国一覧ではありません）', 'AP通信・中間選挙の報道', 'https://apnews.com/article/democrats-house-majority-election-2026-congress-07b3ccbe60db7c1d3d3f3087d8fca721'),
 14: ('Base公式：Introducing Base Denim', 'Base公式・Denim', 'https://www.base.org/blog/denim'),
 15: ('Base公式：How Base is secured in layers（11月24日。11月5日のDenim実装を再確認）', 'Base公式・How Base is secured in layers', 'https://www.base.org/blog/secured-in-layers'),
 16: ('BLS：2026年12月の公表日程', 'BLS・12月の公表日程', 'https://www.bls.gov/schedule/2026/12_sched_list.htm'),
 17: ('BEA：公式公表日程', 'BEA・公表日程', 'https://www.bea.gov/news/schedule/full'),
 18: ('FRB：2026年12月カレンダー', 'FRB・12月カレンダー', 'https://www.federalreserve.gov/newsevents/2026-december.htm'),
 19: ('FRB：FOMC年間日程（12月8〜9日会合は経済見通し公表対象）', 'FRB・FOMC年間日程', 'https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm'),
 20: ('NYSE：公式休場日・取引時間', 'NYSE・休場日・取引時間', 'https://www.nyse.com/trade/hours-calendars'),
 21: ('Uniswap公式：Concentrated Liquidity', 'Uniswap公式・Concentrated Liquidity', 'https://developers.uniswap.org/docs/get-started/concepts/liquidity-providers/concentrated-liquidity'),
 22: ('Uniswap v3 Coreホワイトペーパー', 'Uniswap v3ホワイトペーパー', 'https://app.uniswap.org/whitepaper-v3.pdf'),
}
# every URL / number must be the one in the brief's source list
for n, (_, _, url) in SRC.items():
    assert f'[{n}]' in BRIEF and url in BRIEF, n

def srcs(nums, label='出典', tail=''):
    links = ' ／ '.join(f'<a href="{SRC[n][2]}">{SRC[n][1]}</a>' for n in nums)
    return f'<p class="src">{label}　{links}{tail}</p>'

# ---------------------------------------------------------------- svg helpers
SVG_N = [0]
def svg_open(w, h, label, desc, kind):
    cls = 'wide-plot' if kind == 'wide' else 'mobile-plot'
    SVG_N[0] += 1; n = SVG_N[0]
    return (f'<svg class="chart {cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" aria-describedby="svgd{n}">'
            f'<title>{label}</title><desc id="svgd{n}">{desc}</desc>')

def index_chart(kind):
    W, x0, x1 = (600, 34, 546) if kind == 'wide' else (320, 34, 266)
    top, bot, vmin, vmax = 18, 170, 70, 110
    X = lambda i: x0 + (x1 - x0) * i / 30
    Y = lambda v: top + (vmax - v) / (vmax - vmin) * (bot - top)
    desc = (f'10月31日を100とした31点の推移。BTCは破線、ETHは実線。11月30日はBTCが{ibtc[-1]:.2f}、ETHが{ieth[-1]:.2f}。'
            f'11月の日末価格の最高は4日（BTC {ibtc[4]:.2f}、ETH {ieth[4]:.2f}）、最低は20日（BTC {ibtc[20]:.2f}、ETH {ieth[20]:.2f}）。')
    p = [svg_open(W, 196, 'BTCとETHの日末価格指数', desc, kind)]
    for v in (70, 80, 90, 100, 110):
        col = '#bccbdb' if v == 100 else '#dde4ec'
        p.append(f'<line x1="{x0:.2f}" y1="{Y(v):.2f}" x2="{x1:.2f}" y2="{Y(v):.2f}" stroke="{col}" stroke-width="1"/>'
                 f'<text x="{x0-5:.2f}" y="{Y(v)+4:.2f}" text-anchor="end">{v}</text>')
    for i, anc in ((0, 'start'), (10, 'middle'), (20, 'middle'), (30, 'middle')):
        p.append(f'<text x="{X(i):.2f}" y="190.00" text-anchor="{anc}">{dlab(days[i])}</text>')
    pts = lambda arr: ' '.join(f'{X(i):.2f},{Y(v):.2f}' for i, v in enumerate(arr))
    p.append(f'<polyline points="{pts(ibtc)}" stroke="#76614c" stroke-width="2" fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="6 4"/>'
             f'<circle cx="{x1:.2f}" cy="{Y(ibtc[-1]):.2f}" r="3.4" fill="#76614c"/>'
             f'<text x="{x1+5:.2f}" y="{Y(ibtc[-1])+4-3:.2f}" text-anchor="start" class="direct">{ibtc[-1]:.2f}</text>')
    p.append(f'<polyline points="{pts(ieth)}" stroke="#1e3a6e" stroke-width="2.9" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
             f'<circle cx="{x1:.2f}" cy="{Y(ieth[-1]):.2f}" r="3.4" fill="#1e3a6e"/>'
             f'<text x="{x1+5:.2f}" y="{Y(ieth[-1])+4+4:.2f}" text-anchor="start" class="direct">{ieth[-1]:.2f}</text>')
    p.append('</svg>')
    return ''.join(p)

def range_chart(kind):
    W, x0, x1 = (600, 46, 519) if kind == 'wide' else (320, 46, 239)
    top, bot, vmin, vmax = 24, 190, 1500, 2900
    X = lambda i: x0 + (x1 - x0) * i / 30
    Y = lambda v: top + (vmax - v) / (vmax - vmin) * (bot - top)
    desc = (f'10月31日末から11月30日末までの31点。ETHの11月末価格は{P1:,.2f}ドル。固定した3種類のレンジ（±10%・±18%・±25%）の'
            f'下限をいずれも下回りました。日末価格が下限を下回った回数は、±10%が{LP[.10]["nbelow"]}回、±18%が{LP[.18]["nbelow"]}回、±25%が{LP[.25]["nbelow"]}回です。'
            f'各レンジの下限〜上限は、±10%が約{LP[.10]["lo"]:,.0f}〜{LP[.10]["hi"]:,.0f}ドル、±18%が約{LP[.18]["lo"]:,.0f}〜{LP[.18]["hi"]:,.0f}ドル、±25%が約{LP[.25]["lo"]:,.0f}〜{LP[.25]["hi"]:,.0f}ドルです。')
    p = [svg_open(W, 230, 'ETH日末価格と3種類の固定レンジ', desc, kind)]
    for w, fill in ((.25, '#eef3f9'), (.18, '#dfebf6'), (.10, '#cbdff0')):
        p.append(f'<rect x="{x0}" y="{Y(LP[w]["hi"]):.2f}" width="{x1-x0}" height="{Y(LP[w]["lo"])-Y(LP[w]["hi"]):.2f}" fill="{fill}"/>')
    for v in (1600, 2000, 2400, 2800):
        p.append(f'<line x1="{x0:.2f}" y1="{Y(v):.2f}" x2="{x1:.2f}" y2="{Y(v):.2f}" stroke="#dde4ec" stroke-width="1"/>'
                 f'<text x="{x0-5:.2f}" y="{Y(v)+4:.2f}" text-anchor="end">{v:,}</text>')
    for i, anc in ((0, 'start'), (10, 'middle'), (20, 'middle'), (30, 'middle')):
        p.append(f'<text x="{X(i):.2f}" y="224.00" text-anchor="{anc}">{dlab(days[i])}</text>')
    for w, dash in ((.10, ''), (.18, ' stroke-dasharray="5 3"'), (.25, ' stroke-dasharray="2 3"')):
        for key, name in (('lo', '下限'), ('hi', '上限')):
            y = Y(LP[w][key])
            p.append(f'<line x1="{x0:.2f}" y1="{y:.2f}" x2="{x1:.2f}" y2="{y:.2f}" stroke="#5d7692" stroke-width="1"{dash}/>'
                     f'<text x="{x1+4:.2f}" y="{y+4:.2f}" text-anchor="start">±{int(w*100)}% {name}</text>')
    pts = ' '.join(f'{X(i):.2f},{Y(v):.2f}' for i, v in enumerate(eth))
    p.append(f'<polyline points="{pts}" stroke="#1e3a6e" stroke-width="2.8" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
             f'<circle cx="{x1:.2f}" cy="{Y(eth[-1]):.2f}" r="3.4" fill="#1e3a6e"/></svg>')
    return ''.join(p)

def jd(d): return f'{int(d[5:7])}月{int(d[8:10])}日'

def etf_chart(kind, key, lo, hi, ticks, tag, name):
    W, x0, x1 = (600, 32, 588) if kind == 'wide' else (320, 32, 308)
    Hh, top, bot = 178, 14, 124
    n = len(trade); sw = (x1 - x0) / n; bw = sw * 0.62
    Y = lambda v: top + (hi - v) / (hi - lo) * (bot - top)
    vals = [r[key] for r in trade]
    known = [(i, v) for i, v in enumerate(vals) if v is not None]
    imin = min(known, key=lambda t: t[1]); imax = max(known, key=lambda t: t[1])
    cum = round(sum(v for _, v in known), 1)
    desc = (f'米国の20営業日のうち、公表済み19営業日（11月2〜27日）の{name}の日次資金流出入。0より上は流入、下は流出。'
            f'19営業日累計は{sg(cum/100,2)}億ドル。最大の流出は{jd(trade[imin[0]]["date"])}の{sg(imin[1]/100,2)}億ドル（{sg(imin[1],1)}百万ドル）、最大の流入は{jd(trade[imax[0]]["date"])}の{sg(imax[1]/100,2)}億ドル（{sg(imax[1],1)}百万ドル）。'
            f'11月30日は一部ファンドが未報告のため未確定で、棒を描いていません。')
    p = [svg_open(W, Hh, f'米現物{name}の日次資金流出入', desc, kind)]
    pid = f'hatch-{tag}-{kind}'
    p.append(f'<defs><pattern id="{pid}" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             f'<line x1="0" y1="0" x2="0" y2="5" stroke="#8a96a7" stroke-width="1.6"/></pattern></defs>')
    for t in ticks:
        col = '#9aaabd' if t == 0 else '#dbe3ed'
        lab = '0' if t == 0 else sg(t / 100, 0)   # axis labels in 億ドル (values are 百万ドル)
        p.append(f'<line x1="{x0:.2f}" y1="{Y(t):.2f}" x2="{x1:.2f}" y2="{Y(t):.2f}" stroke="{col}" stroke-width="1"/>'
                 f'<text x="{x0-5:.2f}" y="{Y(t)+4:.2f}" text-anchor="end">{lab}</text>')
    for i, r in enumerate(trade):
        bx = x0 + sw * i + (sw - bw) / 2
        if r[key] is None:
            part = r['pbtc'] if key == 'btc' else r['peth']
            p.append(f'<rect x="{bx:.2f}" y="{top}" width="{bw:.2f}" height="{bot-top}" fill="url(#{pid})" stroke="#8a96a7" stroke-width="1" stroke-dasharray="3 2">'
                     f'<title>{r["date"]}　未確定（一部ファンドが未報告。部分値は図の下の注記を参照）</title></rect>')
            continue
        v = r[key]; y0 = Y(0); y1 = Y(v)
        col = '#0b7a3b' if v > 0 else '#c8102e'
        yy, hh = (y1, y0 - y1) if v > 0 else (y0, y1 - y0)
        p.append(f'<rect x="{bx:.2f}" y="{yy:.2f}" width="{bw:.2f}" height="{hh:.3f}" fill="{col}"><title>{r["date"]}　{sg(v,1)}百万ドル</title></rect>')
    # direct labels (largest outflow / largest inflow), signed
    for (i, v), where in ((imin, 'below'), (imax, 'above')):
        cx = x0 + sw * i + sw / 2
        ty = Y(v) + 13 if where == 'below' else Y(v) - 4
        anc = 'middle'
        if cx < x0 + 18: anc = 'start'
        if cx > x1 - 18: anc = 'end'
        p.append(f'<text x="{cx:.2f}" y="{ty:.2f}" text-anchor="{anc}" class="direct" style="font-size:12px">{sg(v/100,2)}</text>')
    lab_idx = [(0, 'start'), (9, 'middle'), (14, 'middle'), (18, 'middle')]
    for i, anc in lab_idx:
        d = trade[i]['date']; cx = x0 + sw * i + sw / 2
        p.append(f'<text x="{cx if anc!="start" else x0+2:.2f}" y="{Hh-30:.2f}" text-anchor="{anc}">{int(d[5:7])}/{int(d[8:10])}</text>')
    p.append(f'<text x="{x1:.2f}" y="{Hh-6:.2f}" text-anchor="end" style="font-size:12px">斜線の11/30は未確定（棒なし）</text>')
    p.append('</svg>')
    return ''.join(p)

def cum_chart(kind):
    W, x0, x1 = (600, 40, 520) if kind == 'wide' else (320, 40, 250)
    Hh, top, bot = 170, 14, 124
    lo, hi = -62.0, 2.0
    n = len(rep)
    X = lambda i: x0 + (x1 - x0) * i / (n - 1)
    Y = lambda v: top + (hi - v) / (hi - lo) * (bot - top)
    cb = []; ce = []; a_ = b_ = 0.0
    for r in rep:
        a_ += r['btc']; b_ += r['eth']; cb.append(a_ / 100); ce.append(b_ / 100)
    desc = (f'公表済み19営業日（11月2〜27日）の累計の推移（億ドル）。BTC ETFは破線で、11月27日時点で{sg(cb[-1],2)}億ドル。'
            f'ETH ETFは実線で、{sg(ce[-1],2)}億ドル。11月30日は未確定のため含めていません。')
    p = [svg_open(W, Hh, '米現物ETFの公表済み19営業日累計の推移', desc, kind)]
    for t in (-60, -40, -20, 0):
        col = '#9aaabd' if t == 0 else '#dbe3ed'
        p.append(f'<line x1="{x0:.2f}" y1="{Y(t):.2f}" x2="{x1:.2f}" y2="{Y(t):.2f}" stroke="{col}" stroke-width="1"/>'
                 f'<text x="{x0-5:.2f}" y="{Y(t)+4:.2f}" text-anchor="end">{"0" if t == 0 else sg(t, 0)}</text>')
    for i, anc in ((0, 'start'), (9, 'middle'), (14, 'middle'), (18, 'middle')):
        d = rep[i]['date']
        p.append(f'<text x="{X(i) if anc != "start" else x0 + 2:.2f}" y="{Hh-22:.2f}" text-anchor="{anc}">{int(d[5:7])}/{int(d[8:10])}</text>')
    pts = lambda arr: ' '.join(f'{X(i):.2f},{Y(v):.2f}' for i, v in enumerate(arr))
    p.append(f'<polyline points="{pts(cb)}" stroke="#76614c" stroke-width="2" fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="6 4"/>'
             f'<circle cx="{x1:.2f}" cy="{Y(cb[-1]):.2f}" r="3.4" fill="#76614c"/>'
             f'<text x="{x1+5:.2f}" y="{Y(cb[-1])+4:.2f}" text-anchor="start" class="direct">{sg(cb[-1],2)}</text>')
    p.append(f'<polyline points="{pts(ce)}" stroke="#1e3a6e" stroke-width="2.9" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
             f'<circle cx="{x1:.2f}" cy="{Y(ce[-1]):.2f}" r="3.4" fill="#1e3a6e"/>'
             f'<text x="{x1+5:.2f}" y="{Y(ce[-1])+4:.2f}" text-anchor="start" class="direct">{sg(ce[-1],2)}</text>')
    p.append('</svg>')
    return ''.join(p), cb, ce

def bars_neg(items, axis_max):
    h = ['<div class="bars neg">']
    for k, v in items:
        em = ' em' if k == 'ETH' else ''
        w = abs(v) / axis_max * 100
        h.append(f'<span class="barlabel">{k}</span><span class="track" aria-hidden="true"><span class="bar{em}" style="width:{w:.4f}%"></span></span><span class="barvalue">{pc(v)}</span>')
    h.append(f'<div class="baraxis" style="grid-column:2"><span>{M}{axis_max:.0f}%</span><span>0%</span></div></div>')
    return ''.join(h)

# ---------------------------------------------------------------- brief table reader
def brief_rows(header_prefix, n):
    lines = BRIEF.split('\n')
    i = next(k for k, l in enumerate(lines) if l.startswith(header_prefix))
    out = [[c.strip() for c in lines[i + j].split('|')] for j in range(n + 1)]
    return out[0], out[1:]

def table(caption, label, head, rows, rcols=(), nowrap_first=False, hl_rows=()):
    h = [f'<div class="tw" role="region" aria-label="{label}" tabindex="0"><table><caption>{caption}</caption><thead><tr>']
    for j, c in enumerate(head):
        rc = ' class="r"' if j in rcols else ''
        h.append('<th scope="col"' + rc + '>' + c + '</th>')
    h.append('</tr></thead><tbody>')
    for ri, r in enumerate(rows):
        h.append(f'<tr class="hl">' if ri in hl_rows else '<tr>')
        for j, c in enumerate(r):
            cls = []
            if j in rcols: cls.append('r')
            if nowrap_first and j == 0: cls.append('nowrap')
            ca = (' class="' + ' '.join(cls) + '"') if cls else ''
            h.append('<td' + ca + '>' + c + '</td>')
        h.append('</tr>')
    h.append('</tbody></table></div>')
    return ''.join(h)

# ================================================================= content
OUT_HTML = []
w = OUT_HTML.append

TITLE = '2026年11月 クリプト市況まとめと12月の見通し｜大幅下落後の相場とUniswap LP運用への影響'
DESC = ('2026年11月のBTC・ETHなど主要5銘柄の下落、米現物ETFの資金動向、12月の重要日程を解説。'
        'ETH/USDCの固定レンジを例に、下限割れ後の資産構成と1万ドルの月末評価額を比較します。')
OGDESC = '11月はBTC・ETHともに20%超の下落。12月の注目日程と、ETH/USDCのLPで広いレンジでも下限を割った試算を図表で確認します。'
URL = 'https://std-yield-lab.com/column/reports/202611.html'

w(f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<meta name="robots" content="noindex, nofollow">
<meta name="column:category" content="reports">
<meta name="report:as-of" content="2026-12-01">
<meta name="column:date" content="{PUBLISH_DATE}">
<link rel="canonical" href="{URL}">
<meta property="og:url" content="{URL}">
<meta property="og:type" content="article">
<meta property="og:locale" content="ja_JP">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{OGDESC}">
<style>
{CSS.rstrip()}
.cmw tr.hl td{{background:#fff6dc}}
.cmw tr.hl td:first-child{{box-shadow:inset 4px 0 0 #d9951a}}
.cmw .hlnote{{font-size:.84rem;background:#fff6dc;border:1px solid #f0d19b;border-radius:8px;padding:.5em .8em;margin:.6em 0 .9em;line-height:1.7}}
.cmw .meta .nw{{white-space:nowrap}}
.cmw .kpi .sub b{{white-space:nowrap}}
@media(max-width:540px){{.cmw .meta .sep{{display:none}}.cmw .meta .nw{{display:block}}}}
</style>
</head>
<body>
<main class="column-page" id="top"><article class="cmw">
<header>
<div class="mast"><span>MONTHLY MARKET REPORT</span><span>2026 / 11</span></div>
<h1>2026年11月 クリプト市況<wbr><span style="white-space:nowrap">まとめと</span><wbr>12月の見通し<span class="subtitle">{V('大幅下落後の相場とUniswap LP運用への影響').replace('LP運用への影響', '<span style="white-space:nowrap">LP運用への影響</span>')}</span></h1>
<p class="meta"><span class="nw">情報基準日 <time datetime="2026-12-01">2026年12月1日</time></span><span class="sep">　｜　</span><span class="nw">価格は米ドル建て・UTC日末</span></p>
</header>''')

# intro (B, under title)
w('<p>' + G('価格は米ドル建て・UTC日末で統一し、10月31日末と11月30日末を比較しています。UTCの日付が切り替わるのは日本時間の翌朝9時です。ETFは12月1日10:35時点で11月30日分に未報告が残るため、公表済みの19営業日を集計しています。',
            '価格は米ドル建て・UTC日末で統一し、10月31日末と11月30日末を比較しています。UTC（協定世界時）の日付が切り替わるのは日本時間の翌朝9時です。ETF（上場投資信託）は12月1日10:35（日本時間）時点で11月30日分に未報告が残るため、公表済みの19営業日を集計しています。',
            '初出の用語説明（UTC・ETF）を追加') + '</p>')
w(srcs([1, 2, 3, 4, 5]))

# summary box
w('<div class="sum">\n<p class="st">今月の要点</p>')
w('<p><span class="tag">11月</span><span>' + G('BTCは23.12%、ETHは26.18%下落。主要5銘柄がそろって20%を超える下落となりました。',
   'ビットコイン（BTC）は<b class="down">23.12%下落</b>、イーサリアム（ETH）は<b class="down">26.18%下落</b>。主要5銘柄がそろって20%を超える下落となりました。',
   '初出の用語説明（BTC・ETH）と太字・赤字') + '</span></p>')
w('<p><span class="tag">12月</span><span>' + G('米雇用統計、FOMC、CPIが焦点です。日本時間12月10日は、早朝にFOMC結果、夜にCPIが予定されています。',
   '米雇用統計、FOMC（米国の金融政策を決める会合）、CPI（消費者物価指数）が焦点です。<b>日本時間12月10日は、早朝にFOMC結果、夜にCPI</b>が予定されています。',
   '初出の用語説明（FOMC・CPI）と太字') + '</span></p>')
w('<p><span class="tag">LP</span><span>' + G('10月末のETH価格を中心に固定した試算では、±10%・±18%・±25%のすべてが11月末に下限を割りました。広いレンジでも、価格下落による評価損は避けられません。',
   '流動性提供（LP）では、10月末のETH価格を中心に固定した試算で、<b>±10%・±18%・±25%のすべてが11月末に下限（預ける価格帯の下端）を割りました</b>。広いレンジ（預ける価格帯）でも、価格下落による評価損は避けられません。',
   '初出の用語説明（LP・レンジ）と太字。語順を一部調整') + '</span></p>')
w('</div>')
w(srcs([1, 2, 16, 18, 19, 21, 22], label='出典・計算'))
w('<nav aria-label="記事の目次" class="contents"><a href="#market">11月の市況</a><a href="#prices">値動きの流れ</a><a href="#drivers">相場を読む材料</a><a href="#defi">DeFiの動向</a><a href="#outlook">12月の見通し</a><a href="#calendar">12月の重要日程</a><a href="#liquidity">LPの試算</a><a href="#compare">1万ドルの比較</a><a href="#manage">12月の管理</a><a href="#summary">今月の評価</a><a href="#sources">出典</a></nav>')

# ---- 01 performance
w('<section id="market">\n<h2><span class="num">01</span>主要銘柄の月間パフォーマンス</h2>')
w('<div class="grid">' + ''.join(
    f'<div class="kpi"><div class="sym">{k}</div><div class="val down">{pc(chg[k])}</div><div class="sub">月末価格 <b>{px(k, z[k])}ドル</b></div></div>' for k in ('BTC', 'ETH', 'SOL')) + '</div>')
w('<figure><div class="ft">主要5銘柄の月間騰落率</div>' + bars_neg([(k, chg[k]) for k in TOK], 30) +
  '<figcaption>10月31日末から11月30日末まで。左に長い棒ほど、値下がりが大きいことを示します。</figcaption></figure>')
w('<p class="note">SOL（ソラナ）、BNB（BNB Chain）、XRP（XRP Ledger）の各ブロックチェーンで使われる暗号資産です。</p>')
DEVIATIONS.append(('(なし)', 'SOL（ソラナ）、BNB（BNB Chain）、XRP（XRP Ledger）の各ブロックチェーンで使われる暗号資産です。', '初出の用語説明（SOL・BNB・XRP）の追加'))
# table values must equal the brief
head, rows = brief_rows('銘柄 | 10月31日末（USD）', 5)
for r in rows:
    k = r[0]
    assert r[1].replace(',', '') == px(k, a[k]).replace(',', '') and r[2].replace(',', '') == px(k, z[k]).replace(',', ''), r
    assert r[3] == pc(chg[k]), (r, pc(chg[k]))
w('<details open><summary>5銘柄の価格と騰落率</summary>' + table('米ドル建ての日末価格と月間騰落率', '米ドル建ての日末価格と月間騰落率',
  ['銘柄', '10月31日末（ドル）', '11月30日末（ドル）', '月間騰落率'], [[r[0], r[1], r[2], r[3]] for r in rows], rcols=(1, 2, 3)) + '</details>')
w('<p class="note">' + V('月間騰落率＝（11月末価格÷10月末価格−1）×100。') + '</p>')
ethbtc = ((z['ETH'] / z['BTC']) / (a['ETH'] / a['BTC']) - 1) * 100
assert round(ethbtc, 2) == -3.98
w('<p>' + G('今回比較した5銘柄はすべて大幅安となりました。ETHをBTCに換算した価格も約3.98%下がっており、ETHはドル建てだけでなく、BTCとの比較でも弱い動きでした。',
   '今回比較した5銘柄はすべて大幅安となりました。ETHをBTCに換算した価格も約3.98%下がっており、ETHはドル建てだけでなく、BTCとの比較でも弱い動きでした。',
   '(変更なし)') + '</p>')
DEVIATIONS.pop()
w(srcs([1, 2], tail='。' + V('騰落率・ETH/BTCは掲載価格から計算。')))
w('</section>')

# ---- 02 flow
w('<section id="prices">\n<h2><span class="num">02</span>値動きの流れ：月初の反発後に下落し、戻りは限定的</h2>')
w('<figure><div class="ft">BTC・ETHの日末価格指数</div><p class="unit">指数（10月31日＝100）</p>'
  '<div class="legend"><span><i class="linekey dashed"></i>BTC（破線）</span><span><i class="linekey"></i>ETH（実線）</span></div>'
  + index_chart('wide') + index_chart('mobile') +
  f'<figcaption>横軸はUTC日付。10月31日を含む31点です。11月30日の指数はBTCが{ibtc[-1]:.2f}、ETHが{ieth[-1]:.2f}でした。</figcaption></figure>')
rows_d = []
for i, d in enumerate(days):
    lab = f'{d[4:6]}/{d[6:8]}' + ('（基準）' if i == 0 else '')
    rows_d.append([f'<a href="https://coinmarketcap.com/historical/{d}/">{lab}</a>', f'{btc[i]:,.2f}', f'{eth[i]:,.2f}', f'{ibtc[i]:.2f}', f'{ieth[i]:.2f}'])
SCROLLNOTE = '<p class="note">表が画面より広いときは、横にスクロールできます。</p>'
w('<details><summary>BTC・ETHの日次価格と出典を見る（31点）</summary>' + SCROLLNOTE + table('UTC日末の価格（米ドル）と指数（10月31日＝100）', 'UTC日末の価格（米ドル）と指数（10月31日＝100）',
  ['日付・出典', 'BTC（ドル）', 'ETH（ドル）', 'BTC指数', 'ETH指数'], rows_d, rcols=(1, 2, 3, 4)) + '</details>')
def ph(title, text): return f'<p><b>{title}</b>{text}</p>'
w('<div class="phases">')
w(ph('11月1〜4日　いったん反発', V('11月4日の日末価格はBTCが80,405.29ドル、ETHが2,422.31ドル。この日が、11月の日末価格30回の観測で最も高い水準でした。')))
w(ph('11月5〜14日　下落が進む', V('11月14日の日末価格はBTCが64,128.05ドル、ETHが1,769.12ドル。月初の反発を打ち消し、ETHは10月末の2,252.75ドルから大きく水準を切り下げました。')))
w(ph('11月15〜20日　さらに下値を探る', V('11月20日はBTCが58,798.98ドル、ETHが1,619.43ドルとなり、両銘柄とも月内の日末価格の最低値を付けました。')))
w(ph('11月21〜30日　安値からの戻りは月末時点で小幅', V('月末はBTCが59,535.66ドル、ETHが1,663.07ドルでした。20日の日末価格からの上昇率は、それぞれ約1.25%、約2.69%にとどまりました。')))
w('</div>')
assert round((btc[-1] / btc[20] - 1) * 100, 2) == 1.25 and round((eth[-1] / eth[20] - 1) * 100, 2) == 2.69
w('<p class="note">' + V('ここでいう最高・最低は日末価格の比較です。日中も含めた月間高値・安値を示すものではありません。') + '</p>')
w(srcs([1, 2], tail='、および上の日次価格表にある各日付のCoinMarketCap Historical Snapshot。'))
DEVIATIONS.append(('(見出し)', '11月21〜30日　安値からの戻りは月末時点で小幅', '見出しを月末時点の比較であることが分かる表現に調整（途中の戻りは月末より大きかったため）'))
DEVIATIONS.append(('出典：[1][2]、および本資料Eに示した各日付のCoinMarketCap Historical Snapshot。', '出典　[1][2]、および上の日次価格表にある各日付のCoinMarketCap Historical Snapshot。', '「本資料E」（制作資料内の参照）を公開用の表現に置換'))
w('</section>')

# ---- 03 drivers
w('<section id="drivers">\n<h2><span class="num">03</span>相場を読む材料</h2>')
w('<h3>米国の物価と金融政策：追加利上げも議論の対象</h3>')
w('<p>' + V('11月に公表された経済指標は、米景気の拡大と物価上昇の継続を示しました。') + '</p>')
head, rows = brief_rows('日本時間の発表日 | 対象指標 | 公表値', 4)
rows = [[c.replace('＋', '+').replace('7〜9月期実質GDP・', '7〜9月期実質GDP（国内総生産）・').replace('10月PCE物価指数', '10月PCE（個人消費支出）物価指数') for c in r] for r in rows]
DEVIATIONS.append(('7〜9月期実質GDP / 10月PCE物価指数', '7〜9月期実質GDP（国内総生産）/ 10月PCE（個人消費支出）物価指数', '初出の用語説明（GDP・PCE）'))
DEVIATIONS.append(('表の「＋」(全角)', '表の「+」(半角)', 'プラス記号の字形をETF図表と統一'))
w(table('11月に公表された米国の経済指標', '11月に公表された米国の経済指標', ['日本時間の発表日', '対象指標', '公表値'], rows, nowrap_first=True))
w('<p>' + GL('CPIは消費者が買う商品・サービスの物価、PCE物価指数は個人消費に関する物価の動きを見る指標です。コアは食品とエネルギーを除いた数値です。GDPの「前期比年率」は、1四半期の伸びが1年間続いたと仮定した伸び率で、前年比ではありません。', [('コアは食品とエネルギーを除いた数値です。', 'コアは食品とエネルギーを除いた数値です。前月比は前の月との比較、前年比は1年前との比較です。')], '初出の用語説明（前月比・前年比）') + '</p>')
w('<p>' + V('10月CPIの総合・コア前年比は未公表です。2025年10月の政府予算の失効により比較元の調査データが欠けているためで、本稿でも推定値を置きません。') + '</p>')
w(srcs([6, 7, 10, 11]))
w('<p>' + GL('日本時間11月19日に公表された10月会合のFOMC議事要旨では、ほぼ全参加者が、基本的な経済見通しのもとでは追加利上げが適切になる可能性が高いと判断していました。10月会合では政策金利を3.75〜4.00%に据え置いています。', [('FOMC議事要旨では', 'FOMC議事要旨（会合での議論をまとめた公表文書）では'), ('追加利上げが適切', '追加利上げ（政策金利の引き上げ）が適切'), ('政策金利を3.75', '政策金利（金融政策の目安となる短期金利の水準）を3.75')], '初出の用語説明（議事要旨・追加利上げ・政策金利）') + '</p>')
w('<p>' + GL('FOMCは米国の金融政策を決める会合です。この議事要旨は10月会合時点の議論であり、12月の決定そのものではありません。本稿では、利下げだけを前提に相場を考えにくい環境と捉えます。', [('FOMCは米国の金融政策を決める会合です。', 'FOMCは、米連邦準備制度理事会（FRB）の理事などで構成され、米国の金融政策を決める会合です。')], '初出の用語説明（FRB）') + '</p>')
w(srcs([8, 9], tail='。最後の文は本稿の見方。'))

w('<h3>米現物ETF：公表済みの期間では資金流出が続く</h3>')
w('<p>' + GL('ETFは証券取引所で売買できる投資信託です。現物ETFの資金流出入は、暗号資産に向かう資金の一部を確認する材料になります。', [('現物ETFの資金流出入は', '現物ETFは暗号資産の現物を裏付けとするETFで、その資金流出入は'), ('材料になります。', '材料になります。流入が流出を上回った額が純流入、流出が流入を上回った額が純流出です。')], '初出の用語説明（現物ETF・純流入・純流出）') + '</p>')
head, rows = brief_rows('対象 | 11月2〜27日、公表済み19営業日累計', 2)
assert rows[0][1] == '57億8,010万ドルの純流出（約57.80億ドル）' and rows[1][1] == '13億5,680万ドルの純流出（約13.57億ドル）'
assert abs(sum_btc / 100) - 57.801 < 1e-9 and round(sum_btc / 100, 2) == -57.80 and round(sum_eth / 100, 2) == -13.57
w(table('米現物ETFの資金流出入（公表済み19営業日累計）', '米現物ETFの資金流出入（公表済み19営業日累計）', head, rows))
w('<p>' + V('BTC・ETHとも、集計した19営業日のうち17日が純流出、2日が純流入でした。価格が下がったことに加え、公表済みのETFデータでも資金流出が継続しています。12月は流出額の縮小と、純流入が続くかを確認します。') + '</p>')
w('<p>' + GL('この数字は11月の確定月計ではありません。12月1日10:35時点では、11月30日の一部ファンドが未報告でした。Farsideの日次Total欄に数値があっても、全ファンドの報告がそろっているとは限りません。', [('12月1日10:35時点では', '12月1日10:35（日本時間）時点では')], '時刻の時間帯（日本時間）を明記（制作資料Aの記載による）') + '</p>')
pb = [r for r in etf if r['st'] == 'partial'][0]
w('<figure><div class="ft">米国の現物ETFへの資金流出入</div><p class="unit">億ドル　｜　ゼロより上は純流入、下は純流出</p>'
  f'<div class="flow-heading"><span>現物BTC ETF（11月2〜27日、公表済み19営業日累計）</span><span class="down">{sg(sum_btc/100,2)}億ドル</span></div><p class="unit" style="margin:0 0 4px">縦軸の目盛りは3億ドルごと</p>'
  + etf_chart('wide', 'btc', -7.5 * 100, 1.5 * 100, [-600, -300, 0], 'btc', 'BTC ETF') + etf_chart('mobile', 'btc', -7.5 * 100, 1.5 * 100, [-600, -300, 0], 'btc', 'BTC ETF')
  + f'<div class="flow-heading" style="margin-top:.8em"><span>現物ETH ETF（11月2〜27日、公表済み19営業日累計）</span><span class="down">{sg(sum_eth/100,2)}億ドル</span></div><p class="unit" style="margin:0 0 4px">縦軸の目盛りは1億ドルごと</p>'
  + etf_chart('wide', 'eth', -2.2 * 100, 1.0 * 100, [-200, -100, 0, 100], 'eth', 'ETH ETF') + etf_chart('mobile', 'eth', -2.2 * 100, 1.0 * 100, [-200, -100, 0, 100], 'eth', 'ETH ETF')
  + '<figcaption>横軸は米国の取引日（土日と11月26日の感謝祭は休場）。0より下に伸びる棒が流出、上に伸びる棒が流入です。BTCとETHの動きを読み取れるよう、上下の図で縦軸の目盛りを変えています。'
    f'11月30日（斜線）は一部ファンドが未報告のため未確定です。この日の部分値（BTC {sg(pb["pbtc"],1)}百万ドル、ETH {sg(pb["peth"],1)}百万ドル）は、累計に含めていません。</figcaption></figure>')
cum_w, cum_b, cum_e = cum_chart('wide'); cum_m, _, _ = cum_chart('mobile')
assert round(cum_b[-1], 4) == round(sum_btc / 100, 4) and round(cum_e[-1], 4) == round(sum_eth / 100, 4)
w('<figure><div class="ft">公表済み19営業日の累計の推移</div><p class="unit">億ドル　｜　11月2日からの累計。ゼロより下は純流出の累計</p>'
  '<div class="legend"><span><i class="linekey dashed"></i>現物BTC ETF（破線）</span><span><i class="linekey"></i>現物ETH ETF（実線）</span></div>'
  + cum_w + cum_m + f'<figcaption>横軸は米国の取引日。11月27日時点の累計は、BTCが{sg(cum_b[-1],2)}億ドル、ETHが{sg(cum_e[-1],2)}億ドルです。未確定の11月30日は含めていません。</figcaption></figure>')
# daily ETF table
NW = lambda t: f'<span class="nowrap">{t}</span>'
rows_e = []; cb = ce = 0.0
for d in range(2, 31):
    dt = datetime.date(2026, 11, d)
    if dt.weekday() >= 5: continue
    r = next(x for x in etf if x['date'] == f'2026-11-{d:02d}')
    lab = f'11/{d:02d}'
    if r['st'] == 'reported':
        cb += r['btc']; ce += r['eth']
        rows_e.append([NW(lab), sg(r['btc'], 1), sg(r['eth'], 1), sg(round(cb, 1), 1), sg(round(ce, 1), 1)])
    elif r['st'] == 'closed_thanksgiving':
        rows_e.append([NW(lab + '（感謝祭）'), '休場', '休場', '―', '―'])
    else:
        rows_e.append([NW(lab + '（一部未報告）'), '未確定', '未確定', '―', '―'])
assert round(cb, 1) == sum_btc and round(ce, 1) == sum_eth
rows_e.append(['<b><span class="nowrap">11月2〜27日</span><br><span class="nowrap">累計（19営業日）</span></b>', f'<b>{sg(sum_btc,1)}</b>', f'<b>{sg(sum_eth,1)}</b>', '―', '―'])
w('<details><summary>日次のETF資金流出入を見る（公表済み19営業日と、未確定の11月30日）</summary>' + SCROLLNOTE + table('米国取引日ごとの純流出入（百万米ドル）', '米国取引日ごとの純流出入（百万米ドル）',
  ['米国日付', '現物BTC ETF', '現物ETH ETF', 'BTC累計', 'ETH累計'], rows_e, rcols=(1, 2, 3, 4)) + '</details>')
w('<p class="note">' + V('集計元はFarside Investorsで、公的統計や発行体の監査済み数値ではなく、後日修正される場合があります。11月26日の米国市場は感謝祭で休場、27日は短縮取引でした。') + '</p>')
w('<p class="note">11月の米国市場は20営業日（土日と11月26日の感謝祭を除く）で、うち11月2〜27日の19営業日が公表済み、11月30日が未確定です。累計は11月2日からの合計です。ETFは米国の取引日、価格はUTC日末が基準で、締め時刻が異なります。土日は休場のため表から省いています。</p>')
w(srcs([4, 5, 20]))

w('<h3>株式指数の見直しと政治環境</h3>')
w('<p>' + GL('MSCIは11月の指数見直しで、Strategy A、MetaplanetなどをMSCI ACWI IMIから除外すると公表しました。変更は11月30日の取引終了時に実施し、12月1日付で有効とする日程です。', [('MSCIは11月の指数見直しで', '株式指数を算出するMSCIは11月の指数見直しで'), ('MSCI ACWI IMIから', 'MSCI ACWI IMI（世界の株式を幅広く含む指数）から')], '初出の用語説明（MSCI・MSCI ACWI IMI）') + '</p>')
w('<p>' + V('これは企業の株式が指数の対象から外れる話であり、当該企業に保有BTCの売却を直接義務付けるものではありません。指数に連動する株式投資の需給を確認する材料として扱います。暗号資産価格への影響額を、この発表だけから計算することはできません。') + '</p>')
w(srcs([12], tail='。' + V('株式指数とBTC売却を区別する部分は発表内容の解釈。')))
w('<p>' + GL('政治面では、APの11月下旬の報道によると、中間選挙で民主党が上下両院の多数派を確保する見通しとなりました。新しい議会構成となる2027年1月以降の政策運営を確認する材料です。暗号資産に関する個別の規制が、この選挙結果だけで決まったわけではありません。', [('APの11月下旬', 'AP通信の11月下旬')], '略称を出典表記に合わせる') + '</p>')
w(srcs([13], tail='。' + V('議席は報道に基づく集計で、全選挙区の公的確定結果の一覧ではありません。')))
w('<p class="note">' + V('これらは11月の環境を理解する材料です。特定の発表だけで、月間下落のすべてを説明するものではありません。') + '</p>')
w('</section>')

# ---- 04 DeFi
w('<section id="defi">\n<h2><span class="num">04</span>DeFiの動向：Baseの処理基盤が更新</h2>')
w('<p>' + GL('DeFiはブロックチェーン上の仕組みを使う金融サービスです。Baseは11月、更新「Denim」により、正式なブロックの生成間隔を2秒から0.2秒に変更したと発表しました。従来の事前確認の仕組みであるFlashblocksを置き換えています。', [('Baseは11月、', 'Base（取引を処理するブロックチェーンの一つ）は11月、'), ('正式なブロックの生成間隔', '正式なブロック（取引をまとめた記録の単位）の生成間隔')], '初出の用語説明（Base・ブロック）') + '</p>')
w('<p>' + GL('利用者にとっては、取引や残高の更新をより短い間隔で確認できる基盤の変更です。ただし0.2秒で取引の最終確定まで完了する意味ではありません。また、Uniswap v3のLP手数料収入が増えることを、この高速化だけで保証することもできません。', [('Uniswap v3のLP手数料収入', 'Uniswap v3（トークンを交換できる分散型の取引所）のLP手数料収入')], '初出の用語説明（Uniswap）') + '</p>')
w(srcs([14, 15], tail='。' + V('LPへの含意は本稿の解釈。')))
w('</section>')

# ---- 05 outlook
w('<section id="outlook">\n<h2><span class="num">05</span>12月の見通し：価格・資金・金利を合わせて確認</h2>')
w('<p>' + V('本稿の見方は、反発の持続を確認するまでは慎重です。11月は大幅に下がりましたが、下落率の大きさだけで底打ちを判断することはできません。') + '</p>')
w('<div class="gridw"><div class="icard"><h3>反発を支えやすい条件</h3><ul>' +
  ''.join(f'<li>{V(s)}</li>' for s in ['物価上昇の伸びが落ち着き、追加利上げへの警戒が弱まる。', '現物BTC・ETH ETFの資金流出が縮小し、純流入が複数日続く。', '価格が安値を更新しなくなり、反発後の高値を切り上げる。']) +
  '</ul></div><div class="icard"><h3>下落への警戒を強める条件</h3><ul>' +
  ''.join(f'<li>{V(s)}</li>' for s in ['物価上昇が続き、FOMCが一段の金融引き締めを示唆する。', 'ETFの資金流出が続く。', '短い反発の後に再び安値を更新する。']) + '</ul></div></div>')
w('<p>' + V('これらは確認する条件であり、将来価格を保証する予測ではありません。特に12月10日は、早朝のFOMCを確認した後、同日夜のCPIにも注意が必要です。') + '</p>')
w(srcs([4, 5, 8, 16, 18], label='参照', tail='。' + V('条件の整理は本稿の見方。')))
w('</section>')

# ---- 06 calendar
w('<section id="calendar">\n<h2><span class="num">06</span>12月の重要日程</h2>')
w('<p>' + G('すべて日本時間。2026年12月1日確認の公式予定です。', 'すべて日本時間。2026年12月1日確認の公式予定です。', '(変更なし)') + '</p>')
DEVIATIONS.pop()
head, rows = brief_rows('日本時間 | イベント | 確認すること', 8)
hl = [i for i, r in enumerate(rows) if r[0].startswith('12月10日')]
assert len(hl) == 3
rows2 = []
for i, r in enumerate(rows):
    if r[1].startswith('米JOLTS'):
        r = [r[0], r[1].replace('米JOLTS', '米JOLTS（求人労働異動調査）', 1), r[2]]
        DEVIATIONS.append(('米JOLTS・10月分', r[1], '初出の用語説明（JOLTS）'))
    m = re.match(r'^(\d+月\d+日（.）)(\d\d:\d\d)$', r[0]); assert m, r[0]
    when = f'{m.group(1)}<br>{m.group(2)}'
    if i in hl:
        when += '（早朝）' if m.group(2) < '12:00' else '（夜）'
    rows2.append([when] + r[1:])
w(table('12月の重要日程（日本時間）', '12月の重要日程（日本時間）', head, rows2, nowrap_first=True, hl_rows=hl))
w('<p class="hlnote"><b>12月10日（木）は、同じ日に2つの大きな発表があります。</b>FOMC結果は早朝4時、CPIは夜の22時30分です。米東部標準時では、FOMC結果は12月9日午後2時、CPIは12月10日午前8時30分にあたります。</p>')
DEVIATIONS.append(('(なし)', '米東部標準時では、FOMC結果は12月9日午後2時、CPIは12月10日午前8時30分にあたります。', '日本時間と米国現地の日付のずれによる読み違いを防ぐ換算の追記（時差14時間は本文Bの記載、FOMCの時刻はFRBカレンダーで確認済み）'))
w('<p>' + GL('12月は米東部標準時と日本時間の時差が14時間です。FOMC会合は米国現地12月8〜9日で、結果発表は日本時間10日早朝となります。米国市場は12月25日がクリスマス休場、24日は短縮取引予定です。暗号資産自体の取引時間とは異なります。', [('暗号資産自体の取引時間とは異なります。', '米国市場の休場・短縮取引は、暗号資産自体の取引時間とは別です。')], '主語を補い文意を明確化') + '</p>')
w(srcs([16, 17, 18, 19, 20]))
w('</section>')

# ---- 07 LP
w('<section id="liquidity">\n<h2><span class="num">07</span>Uniswap LPへの影響：広いレンジでも下限を割った月</h2>')
w('<p>' + GL('LP（流動性提供）は、資産の交換に使う資金を預け、取引手数料の一部を受け取る仕組みです。Uniswap v3では、交換に資金を使う価格範囲を決めます。', [('価格範囲を決めます。', '価格範囲（レンジ）を決めます。')], '初出の用語説明（レンジ）') + '</p>')
PREMISE = 'ここでは、Base上のUniswap v3で、ETHとUSDC（米ドルに連動する暗号資産）を組み合わせたプール（交換用に預けられた資金の集まり）を想定し、取引手数料率は0.3%とします。0.3%は取引ごとにかかる手数料の率で、月利・年利ではありません。この0.3%は仕組みの説明上の想定で、本稿の試算の数値には使っていません。以下の表とグラフは、CoinMarketCapの日末価格から計算した理論値であり、実際のプールやウォレットの運用結果ではありません。'
DEVIATIONS.append(('(制作要件6)', PREMISE, '制作要件6に基づく前提の明記を追加（本文Bにない文。Base・Uniswap v3・ETH/USDC・手数料率0.3%・月利/年利ではない）'))
w('<p>' + PREMISE + '</p>')
w('<p>' + GL('ETH/USDCでは価格が下がるにつれてUSDCがETHに置き換わり、下限を下回ると、そのポジションの交換用資産はETHのみになります。レンジ外にいる間は新たな取引手数料を得られず、価格がレンジに戻ると再び取引に参加します。過去に獲得した手数料は別に残り得ます。', [('そのポジションの交換用資産', 'そのポジション（預け入れた資金）の交換用資産')], '初出の用語説明（ポジション）') + '</p>')
w(srcs([21, 22]))
w('<p>' + GL('10月31日末のETH価格2,252.75ドルを中心に、11月末まで範囲を変えない場合を試算しました。', [('2,252.75ドルを中心に、', '2,252.75ドルを中心に、それぞれ上下10%・18%・25%の幅で、')], '±の意味（上下の幅）を明示') + '</p>')
w('<figure><div class="ft">10月末を中心に固定した価格帯とETHの日末価格</div><p class="unit">米ドル / ETH　｜　濃い実線はETHの日末価格</p>'
  + range_chart('wide') + range_chart('mobile') +
  f'<figcaption>10月31日〜11月30日（UTC）。11月末の{P1:,.2f}ドルは、±10%の下限（{LP[.10]["lo"]:,.2f}ドル）を約{LP[.10]["lo"]-P1:,.0f}ドル、±25%の下限（{LP[.25]["lo"]:,.2f}ドル）も約{LP[.25]["lo"]-P1:,.0f}ドル下回りました。</figcaption></figure>')
head, rows = brief_rows('幅 | 下限〜上限（USD、概数）', 3)
exp = {'±10%': (2027, 2478), '±18%': (1847, 2658), '±25%': (1690, 2816)}
for r, w_ in zip(rows, (.10, .18, .25)):
    lo_, hi_ = exp[r[0]]
    assert round(LP[w_]['lo']) == lo_ and round(LP[w_]['hi']) == hi_ and r[1] == f'{lo_:,}〜{hi_:,}', r
    assert r[3] == f'{LP[w_]["nbelow"]}回' and r[2] == '下限より下'
rows = [[r[0], r[1], '下限を下回る', r[3]] for r in rows]
w(table('10月末に設定した各レンジの11月末の状態（手数料を除く）', '10月末に設定した各レンジの11月末の状態（手数料を除く）',
        ['幅', '下限〜上限（ドル、概数）', '11月末の状態', '日末30回のうち範囲外だった回数'], rows, rcols=(3,)))
w('<p>' + V('11月末のETHは1,663.07ドルで、3種類とも下限を下回りました。したがって、この条件では、どのLPも月末の交換用資産は100%ETHとなります。幅を広げても、ETH価格の下落に伴う評価損がなくなるわけではありません。') + '</p>')
w('<p>' + V('範囲外回数は1日1回の日末価格で判定したものです。「19日間まったく手数料が出なかった」「稼働率は何%だった」という読み替えはできません。') + '</p>')
w('<p class="note">' + GL('これはUSDC＝1ドル、再設定なし、手数料・費用なしの理論試算です。Baseの実際のプール価格や設定可能な価格刻みを再現した運用実績ではありません。', [('再現した運用実績ではありません。', '再現したものではなく、実際の運用実績でもありません。')], '係り受けの曖昧さを解消') + '</p>')
w(srcs([1, 2, 21, 22], label='出典・計算', tail='、日次価格は上の日次価格表。'))
DEVIATIONS.append(('出典・計算：[1][2][21][22]、日次価格は本資料E。', '出典・計算　[1][2][21][22]、日次価格は上の日次価格表。', '「本資料E」を公開用の表現に置換'))
w('</section>')

# ---- 08 comparison
w('<section id="compare">\n<h2><span class="num">08</span>1万ドルを置いた場合の比較</h2>')
w('<p>' + V('10月末にそれぞれ1万ドルを置き、11月末まで変更しなかった場合の比較です。手数料収入や費用は含めていません。') + '</p>')
head, rows = brief_rows('配置方法 | 月末評価額（USD）', 5)
head = [h.replace('（USD）', '（ドル）') for h in head]
vals = [('全額ETH', HOLD_ETH), ('ETH・USDC<br>50:50保有', HOLD_55), ('LP ±25%', LP[.25]['vlp']), ('LP ±18%', LP[.18]['vlp']), ('LP ±10%', LP[.10]['vlp'])]
for r, (nm, v) in zip(rows, vals):
    assert r[1] == f'{v:,.2f}' and r[2] == pc((v / V0 - 1) * 100), (r, v)
bh = ['<div class="bars">']
for nm, v in vals:
    em = ' em' if nm.startswith('LP') else ''
    bh.append(f'<span class="barlabel">{nm}</span><span class="track" aria-hidden="true"><span class="bar{em}" style="width:{v/V0*100:.4f}%"></span></span>'
              f'<span class="barvalue">{v:,.0f}ドル <span class="pct">({pc((v/V0-1)*100,1)})</span></span>')
bh.append('<div class="baraxis" style="grid-column:2"><span>0ドル</span><span>10,000ドル</span></div></div>')
w('<figure><div class="ft">1万ドルを5通りに置いた場合の11月末評価額</div>' + ''.join(bh) +
  '<figcaption><b>手数料収入・費用を含まない試算</b>です。ガス代（ネットワーク利用料）・売買費用も含みません。括弧内は元本1万ドルからの増減率です。図は丸めた表示で、正確な値は下の表にあります。</figcaption></figure>')
w(table('10月末に1万ドルを置いた場合の11月末評価額（手数料収入・費用を含まない試算）', '10月末に1万ドルを置いた場合の11月末評価額（手数料収入・費用を含まない試算）',
        head, [[r[0], r[1], r[2]] for r in rows], rcols=(1, 2)))
w('<p class="note">' + V('前提はETHが2,252.75ドルから1,663.07ドルへ下落、USDC＝1ドル、途中の追加・引出・再設定・資産配分の調整なしです。') + '</p>')
w('<p>' + GL('今回の条件では、LPは全額ETH保有より月末評価額の下落が小さい一方、初期50:50保有よりは下落が大きくなりました。ただし各LPの初期ETH比率は同じではありません。レンジが広いほど初期USDC比率も高いため、差をレンジ幅だけの効果とは説明できません。', [('初期50:50保有よりは下落が大きくなりました。', '初期50:50保有よりは下落が大きくなりました（いずれも手数料・費用を含みません）。')], '「手数料・費用を含まない」の明示') + '</p>')
_ratios = {w_: LP[w_]['x0'] * P0 / V0 * 100 for w_ in LP}
for w_, v_ in ((.10, '47.55795078'), (.18, '45.67646935'), (.25, '44.07178149')):
    assert v_ in BRIEF and abs(_ratios[w_] - float(v_)) < 1e-6
w('<p class="note">初期1万ドルのうちETHの割合（10月末価格で評価）は、±10%で約' + f'{_ratios[.10]:.1f}' + '%、±18%で約' + f'{_ratios[.18]:.1f}' + '%、±25%で約' + f'{_ratios[.25]:.1f}' + '%です。レンジ幅によって初期の比率が異なります。</p>')
DEVIATIONS.append(('(なし)', '初期のETH評価額比率は…（D記載の初期ETH評価額比率を丸めて掲載）', '各LPの初期ETH比率が同じでないことを数字で示す追記（制作要件7に沿う）'))
w('<h3>同じ初期数量を保有した場合との差（IL）</h3>')
w('<p>' + V('IL（インパーマネントロス）は、LPへ入れたものと同じ初期数量のETH・USDCをそのまま保有した場合と比べる差です。') + '</p>')
head, rows = brief_rows('幅 | LP月末額 | 同じ初期数量を保有した月末額', 3)
for r, w_ in zip(rows, (.10, .18, .25)):
    d = LP[w_]
    assert r[1] == f'{d["vlp"]:,.2f}' and r[2] == f'{d["vh"]:,.2f}', r
    assert r[3].replace(' USD', '') == sg(d['il'], 2) and r[4] == pc(d['ilp']), (r, d['il'])
w(SCROLLNOTE)
w(table('同じ初期数量の保有との比較（米ドル、手数料・費用なし）', '同じ初期数量の保有との比較（米ドル、手数料・費用なし）',
        ['幅', 'LP月末額', '同じ初期数量を保有した月末額', '差額（LP−保有）', '保有額に対する差'],
        [[r[0], r[1], r[2], r[3].replace(' USD', ''), r[4]] for r in rows], rcols=(1, 2, 3, 4)))
w('<p class="note">各値は四捨五入前の値から計算しているため、表の数値どうしの差と0.01ドルずれる場合があります。</p>')
w('<p>' + V('この差を手数料収入でどこまで補えたかは、実際の獲得手数料と費用がなければ判断できません。ILは別途請求される費用ではなく、比較上の評価額の差です。月末評価額からILをもう一度引くと、同じ影響を二重に計上してしまいます。') + '</p>')
w('<p>' + GL('また、上表のIL率の分母は「同じ初期数量を保有した月末額」です。初期1万ドルを分母にした月間変化率とは基準が違うため、両者を単純に足し引きしません。', [('上表のIL率の分母は', '上表の「保有額に対する差」の分母は')], '表の列名に合わせて参照先を明確化（「IL率」→「保有額に対する差」）') + '</p>')
w(srcs([1, 2, 21, 22], label='出典・計算', tail='。計算の前提は、<a href="#sources">末尾の「出典・計算の前提」</a>にまとめています。'))
DEVIATIONS.append(('出典・計算：[1][2][21][22]。計算仕様は本資料D。', '出典・計算　[1][2][21][22]。計算の前提は、末尾の「出典・計算の前提」にまとめています。', '「本資料D」を公開用の表現に置換'))
w('</section>')

# ---- 09 management
w('<section id="manage">\n<h2><span class="num">09</span>12月の管理で確認したいこと</h2>')
w('<h3>① ETHを何枚保有しているかを先に確認する</h3><p>' + GL('下限割れ後は、当該LPの交換用資産がETHに偏っています。レンジを組み直す前に、さらに価格が下がった場合でも保有を続けられる枚数・金額かを確認します。', [('当該LPの', 'そのLPの')], '「当該LP」を平易な表現に') + '</p>')
w('<h3>② レンジを組み直す際は、資産交換と費用も確認する</h3><p>' + GL('現在値を含むレンジへ再設定すると、取引への参加を再開できます。ただしETHの一部をUSDCへ交換する場合があり、売買費用やガス代も生じます。単に手数料を再開したいという理由だけでなく、その後に持つETHとUSDCの量を基準に考えます。', [('単に手数料を再開したいという理由だけでなく', '単に手数料の獲得を再開したいという理由だけでなく')], '日本語の誤用を修正（手数料を再開→手数料の獲得を再開）') + '</p>')
w('<h3>③ 広いレンジ・狭いレンジ・待機資金の役割を確認する</h3><p>' + GL('広いレンジは外れにくさ、狭いレンジは範囲内で資金を集中的に使う効率、待機資金は急変後の対応余地という役割があります。狭いレンジが必ず多くの手数料を生むわけではなく、取引量や競合する流動性によって結果は変わります。', [('待機資金は', '待機資金（預けていない資金）は')], '初出の用語説明（待機資金）') + '</p>')
w('<h3>④ 手数料と資産全体の増減を合わせて見る</h3><p>' + GL('月末の保有資産と未回収手数料を評価し、途中の入出金を調整して、月初からいくら増減したかを確認します。同じ初期数量を保有し続けた場合との比較は、別の比較軸として確認します。', [('未回収手数料を評価し', '未回収手数料（まだ受け取っていない手数料）を評価し')], '初出の用語説明（未回収手数料）') + '</p>')
w('<p>' + V('11月末価格を基準に12月の範囲を計算する場合の参考値：') + '<br>' + V('ETH 1,663.07ドルを仮の中心とすると、±10%は約1,497〜1,829ドル、±18%は約1,364〜1,962ドル、±25%は約1,247〜2,079ドルです。これは算術計算の例であり、現在値に基づく推奨レンジではありません。実際の設定には、その時点の価格、資産配分、費用を使います。') + '</p>')
for wd, lo_, hi_ in ((.10, 1497, 1829), (.18, 1364, 1962), (.25, 1247, 2079)):
    assert round(P1 * (1 - wd)) == lo_ and round(P1 * (1 + wd)) == hi_
w('</section>')

# ---- 10 summary
w('<section id="summary">\n<h2><span class="num">10</span>今月の評価</h2>')
w('<p>' + V('11月は主要暗号資産が大幅に下落し、ETFの公表済みデータでも資金流出が続いた月でした。12月は金融政策と物価を確認しながら、価格と資金の両面で反発が続く条件がそろうかを見ていきます。') + '</p>')
w('<div class="quote">' + V('LPでは、範囲を広く取っても下限を割る場合があることを確認できました。運用を長く続けるだけで利益やILの解消が保証されるものではありません。手数料、ETH保有量、資産全体の評価額を合わせて管理することが大切です。') + '</div>')
w('</section>')

# ---- footer
w('<footer id="sources">\n<h2>出典・計算の前提</h2>')
w('<ol class="source-list">' + ''.join(f'<li><a href="{u}">{full}</a></li>' for n, (full, short, u) in SRC.items()) + '</ol>')
w('<p class="note">' + V('価格の日次出典はEに個別URLを記載。') .replace('価格の日次出典はEに個別URLを記載。', '価格の日次出典は、日次価格表の各日付のリンク（CoinMarketCap Historical Snapshot）に記載しています。') +
  V('価格・ETFは民間データ提供元の公表値であり、政府統計ではありません。経済統計と政策・予定はBLS、BEA、FRB、取引時間はNYSE、プロジェクト更新はBaseの一次資料を参照しています。') + '</p>')
DEVIATIONS.append(('価格の日次出典はEに個別URLを記載。', '価格の日次出典は、日次価格表の各日付のリンク（CoinMarketCap Historical Snapshot）に記載しています。', '「E」への参照を公開用の表現に置換'))
w('<h3>計算の前提（LPの試算）</h3><ul>'
  '<li>Uniswap v3の集中流動性の式で計算しました。レンジは10月31日末のETH価格2,252.75ドルの上下に、±10%・±18%・±25%の幅で置いています。</li>'
  '<li>USDC＝1ドル。11月末まで範囲の変更・追加・引出・再設定はなく、手数料収入・ガス代・売買費用・手数料の再投資は含めていません。</li>'
  '<li>Baseの実際のプール価格や、設定できる価格刻みは再現していません。</li>'
  '<li>日末の範囲外判定は、11月1〜30日の30点について、価格が下限を下回るか上限を上回るかで数えました（10月31日の基準点は含めません）。実際に範囲外にいた時間ではありません。</li>'
  '</ul>')
w('<p class="disc">' + V('本記事は市場動向と流動性提供の仕組みを説明するための情報です。数値は記載した基準時点のもので、LPの表は実運用成績ではなく条件を固定した試算です。') + '</p>')
w('<p class="footnav"><a href="#top">記事の先頭へ戻る ↑</a>　<a href="https://std-yield-lab.com/column/">コラム一覧へ</a></p>')
w('</footer>\n\n</article></main>\n</body>\n</html>\n')

html_out = '\n'.join(OUT_HTML)
open(OUT, 'w', encoding='utf-8').write(html_out)
print('written', OUT, len(html_out.encode('utf-8')), 'bytes')
DEVIATIONS.append(('② レンジを戻す際は、…', '② レンジを組み直す際は、…', '見出しの語を①の表現と統一（「戻す」→「組み直す」）'))
json.dump([{'brief': b, 'draft': d, 'why': w_} for b, d, w_ in DEVIATIONS], open(OUT.replace('.html', '_deviations.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('deviations from brief wording:')
for b, s, why in DEVIATIONS:
    print(' -', why)
