import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="국내 주식 현황",
    page_icon="🇰🇷",
    layout="wide"
)

STOCKS = {
    "삼성전자":   "005930.KS",
    "SK하이닉스": "000660.KS",
    "LG전자":    "066570.KS",
    "현대자동차": "005380.KS",
    "포스코홀딩스": "005490.KS",
    "카카오":    "035720.KS",
    "NAVER":    "035420.KS",
    "셀트리온":  "068270.KS",
    "LG화학":   "051910.KS",
    "KB금융":   "105560.KS",
}

@st.cache_data(ttl=300)
def fetch_stocks():
    rows = []
    for name, ticker in STOCKS.items():
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="1y")
            if not hist.empty and len(hist) >= 2:
                cur = hist['Close'].iloc[-1]
                prev = hist['Close'].iloc[-2]
                diff = cur - prev
                pct = diff / prev * 100
                high_52 = hist['High'].max()
                low_52 = hist['Low'].min()
                vol = hist['Volume'].iloc[-1]
                
                rows.append({
                    "종목명":     name,
                    "현재가":     cur,
                    "전일종가":   prev,
                    "전일비":     diff,
                    "등락률":     pct,
                    "52주 최고":  high_52,
                    "52주 최저":  low_52,
                    "거래량":     vol,
                })
            else:
                rows.append({
                    "종목명": name, "현재가": None, "전일종가": None,
                    "전일비": None, "등락률": None,
                    "52주 최고": None, "52주 최저": None, "거래량": None,
                })
        except Exception:
            rows.append({
                "종목명": name, "현재가": None, "전일종가": None,
                "전일비": None, "등락률": None,
                "52주 최고": None, "52주 최저": None, "거래량": None,
            })
    return pd.DataFrame(rows)

# ── 헤더 ─────────────────────────────────────────────────────────────────────
st.title("🇰🇷 국내 주식 현황")
st.caption(f"기준 시각: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  |  데이터: Yahoo Finance  |  5분 캐시")

with st.spinner("데이터 수집 중..."):
    df = fetch_stocks()

# ── 상단 요약 카드 ────────────────────────────────────────────────────────────
cols = st.columns(5)
for i, row in df.iterrows():
    pct = row["등락률"]
    price = f"{row['현재가']:,.0f}" if pd.notna(row["현재가"]) else "—"
    delta = f"{pct:+.2f}%" if pd.notna(pct) else "—"
    cols[i % 5].metric(label=row["종목명"], value=f"{price} 원", delta=delta)

st.markdown("---")

# ── 등락률 현황표 ─────────────────────────────────────────────────────────────
st.subheader("📊 등락률 현황표")

c1, c2 = st.columns([2, 8])
with c1:
    sort_opt = st.selectbox(
        "정렬",
        ["등락률 높은순", "등락률 낮은순", "종목명순"],
        label_visibility="collapsed"
    )

sorted_df = df.copy()
if sort_opt == "등락률 높은순":
    sorted_df = sorted_df.sort_values("등락률", ascending=False, na_position="last")
elif sort_opt == "등락률 낮은순":
    sorted_df = sorted_df.sort_values("등락률", ascending=True, na_position="last")

# Safe calculation of max_abs
valid_pcts = sorted_df["등락률"].dropna()
max_abs = valid_pcts.abs().max() if not valid_pcts.empty else 1.0
if pd.isna(max_abs) or max_abs == 0:
    max_abs = 1.0

def bar(pct, mx):
    if pd.isna(pct) or pct is None:
        return ""
    n = min(int(abs(pct) / mx * 12), 12)
    return "█" * n + "░" * (12 - n)

rows_html = ""
for _, r in sorted_df.iterrows():
    pct = r["등락률"]
    up   = pd.notna(pct) and pct >= 0
    fg   = "#c0392b" if up else "#1a5276"
    bg   = "#fff5f5" if up else "#eaf4fb"
    sign = "▲" if up else "▼"

    pct_label = f"{sign} {abs(pct):.2f}%" if pd.notna(pct) else "—"
    diff_str  = f"{r['전일비']:+,.0f}" if pd.notna(r['전일비']) else "—"
    cur_str   = f"{r['현재가']:,.0f} 원" if pd.notna(r['현재가']) else "—"
    prev_str  = f"{r['전일종가']:,.0f}" if pd.notna(r['전일종가']) else "—"
    hi_str    = f"{r['52주 최고']:,.0f}" if pd.notna(r['52주 최고']) else "—"
    lo_str    = f"{r['52주 최저']:,.0f}" if pd.notna(r['52주 최저']) else "—"
    vol_str   = f"{int(r['거래량']):,}" if pd.notna(r['거래량']) else "—"
    bar_str   = bar(pct, max_abs)

    rows_html += f"""
<tr style="background:{bg}; border-bottom:1px solid #e0e0e0">
  <td style="padding:11px 16px; font-weight:700; font-size:15px; white-space:nowrap">{r['종목명']}</td>
  <td style="padding:11px 16px; text-align:right; font-size:15px; font-weight:600">{cur_str}</td>
  <td style="padding:11px 16px; text-align:right; color:{fg}; font-weight:600">{diff_str}</td>
  <td style="padding:11px 16px; text-align:center; color:{fg}; font-weight:800; font-size:16px; white-space:nowrap">{pct_label}</td>
  <td style="padding:11px 16px; font-family:monospace; color:{fg}; font-size:14px; letter-spacing:1px">{bar_str}</td>
  <td style="padding:11px 16px; text-align:right; color:#555; font-size:13px">{prev_str}</td>
  <td style="padding:11px 16px; text-align:right; color:#c0392b; font-size:13px">{hi_str}</td>
  <td style="padding:11px 16px; text-align:right; color:#1a5276; font-size:13px">{lo_str}</td>
  <td style="padding:11px 16px; text-align:right; color:#777; font-size:12px">{vol_str}</td>
</tr>"""

html = f"""
<style>
  table.kt {{ width:100%; border-collapse:collapse; border-radius:10px; overflow:hidden;
              box-shadow:0 2px 8px rgba(0,0,0,.12); font-family:'Malgun Gothic',sans-serif }}
  table.kt thead tr {{ background:#1c2e4a; color:#fff }}
  table.kt thead th {{ padding:13px 16px; font-size:14px; font-weight:600; text-align:center; white-space:nowrap }}
  table.kt tbody tr:hover {{ filter:brightness(.96) }}
</style>
<table class="kt">
  <thead>
    <tr>
      <th style="text-align:left">종목명</th>
      <th>현재가</th>
      <th>전일비</th>
      <th>등락률</th>
      <th style="text-align:left">등락 강도</th>
      <th>전일종가</th>
      <th style="color:#f1948a">52주 최고</th>
      <th style="color:#85c1e9">52주 최저</th>
      <th>평균 거래량</th>
    </tr>
  </thead>
  <tbody>{rows_html}</tbody>
</table>"""

st.markdown(html, unsafe_allow_html=True)

# ── 하단 범례 ─────────────────────────────────────────────────────────────────
st.markdown(
    "<div style='margin-top:12px; font-size:12px; color:#999'>"
    "🔴 상승 &nbsp;|&nbsp; 🔵 하락 &nbsp;|&nbsp; "
    "등락 강도는 당일 최대 등락폭 대비 상대 크기"
    "</div>",
    unsafe_allow_html=True
)
