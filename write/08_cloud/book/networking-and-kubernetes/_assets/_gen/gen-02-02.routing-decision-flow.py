# 02-02.routing-decision-flow — 라우팅 경로 결정 4단계 (실제 값 갈림길)
# 2026-12-28 R2 수정(F9 + §6 권장):
#   - 본문 ip route show·적용 문제 C 와 경로(/0·/16·/24 둘, eth0 metric 100 vs eth1 metric 200) 100% 일치
#   - table 200 갈래(10.244.1.66 → default via 192.168.0.254)도 4단계 neighbor 표 MAC 해석을 거쳐 송신하도록 연결
# 타입 스펙: type-flowchart — 값과 필드가 논지(실제 값 갈림길). 타원=시작·끝, 마름모=분기, 사각=처리, 점=합류.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 1008
d = D(W, H, "ROUTING DECISION · ACTUAL VALUE FLOW",
      "라우팅 경로 결정 4단계 — ip rule부터 neighbor MAC 해석까지",
      "목적지 10.0.0.5 패킷이 출발지(10.244.1.66 vs 192.168.0.10)에 따라 "
      "1 ip rule 정책 테이블 선택(table 200 vs main), 2 최장 프리픽스(/24 vs /16 vs /0), "
      "3 metric(eth0 100 vs eth1 200)을 거치고, 두 갈래 모두 4 neighbor 표 MAC 해석(REACHABLE vs STALE)을 거쳐 eth0으로 송신되는 흐름이다.",
      lead="1 정책 테이블 선택이 최장 프리픽스보다 먼저 돌고, 모든 경로가 마지막에 neighbor MAC을 해석한다")

MX = 328          # 메인 경로 축
RX = 716          # 오른쪽 분기 축
CORR_X = 896      # table 200 우회 세로 통로 (오른쪽 상자 끝 836 + 60px 여백)
DW, DH = 304, 96  # 마름모 크기 (176..480)


def oval(cx, cy, w, h, title, sub, c=RULE, tc=INK):
    d.o.append(f'<rect x="{cx-w//2}" y="{cy-h//2}" width="{w}" height="{h}" rx="{h//2}" '
               f'fill="{c+"14" if c != RULE else PAPER2}" stroke="{c}" stroke-width="1.3"/>')
    d.t(cx, cy - 4, title, 13, tc, KR, "middle", 600)
    d.t(cx, cy + 16, sub, 12, MUTED, MONO)


def diamond(cx, cy, title, sub, c=RULE, focal=False):
    hw, hh = DW // 2, DH // 2
    fill = f"{ACC}12" if focal else PAPER2
    sw = 1.6 if focal else 1.2
    stroke = ACC if focal else c
    d.o.append(f'<path d="M {cx} {cy-hh} L {cx+hw} {cy} L {cx} {cy+hh} L {cx-hw} {cy} Z" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    d.t(cx, cy - 6, title, 13, ACC if focal else INK, KR, "middle", 600)
    d.t(cx, cy + 14, sub, 12, INK if focal else MUTED, MONO)


def rect_step(cx, cy, w, h, title, line1, line2=None, c=RULE, dim=False):
    fill = PAPER if dim else (f"{c}12" if c != RULE else PAPER2)
    d.box(cx - w // 2, cy - h // 2, w, h, fill, c, 1.2 if not dim else 1.0, 6)
    tc = MUTED if dim else (c if c != RULE else INK)
    if line2:
        d.t(cx, cy - 18, title, 13, tc, KR, "middle", 600)
        d.t(cx, cy + 4, line1, 12, INK if not dim else SOFT, MONO)
        d.t(cx, cy + 24, line2, 12, SOFT, KR)
    else:
        d.t(cx, cy - 4, title, 13, tc, KR, "middle", 600)
        d.t(cx, cy + 16, line1, 12, SOFT if dim else MUTED,
            MONO if all(ord(ch) < 128 or ch in '· ' for ch in line1) else KR)


# ── 시작 타원 ───────────────────────────────────────────────────
oval(MX, 128, 404, 52, "시작: dst 10.0.0.5 패킷 유입", "src 10.244.1.66 vs src 192.168.0.10")
d.path(f"M {MX} 154 L {MX} 192", MUTED, 1.5, m="ar")

# ── 1단계: ip rule 정책 테이블 선택 (핵심 분기 · focal 1곳) ──────────
diamond(MX, 244, "1 ip rule 테이블 선택", "100: from 10.244.1.0/24?", focal=True)
d.t(160, 236, "0: local 우선", 12, SOFT, KR, "end")
d.t(160, 256, "32766: main 기본", 12, SOFT, KR, "end")

# 1단계 오른쪽 갈래: src 10.244.1.66 → table 200 (main 미조회, 4단계 neighbor 로 합류)
d.path(f"M {MX+DW//2} 244 L {RX-120-8} 244", WARN, 1.5, m="warn")
d.t(536, 232, "예 · 10.244.1.66", 12, WARN, KR, "middle", 600)
rect_step(RX, 244, 240, 68, "table 200 조회", "default via 192.168.0.254", c=WARN)

# 1단계 아래 갈래: src 192.168.0.10 → table main
d.path(f"M {MX} 292 L {MX} 348", INFO, 1.5, m="info")
d.t(MX + 12, 324, "아니오 · 192.168.0.10 → table main", 12, INFO, KR, "start", 600)

# ── 2단계: 최장 프리픽스 일치 (LPM) ───────────────────────────────
rect_step(MX, 396, 356, 84, "2 최장 프리픽스 일치 (LPM)",
          "/0 · /16 탈락 → 10.0.0.0/24 선택",
          "가장 좁은 서브넷 우선", c=INFO)
d.path(f"M {MX} 438 L {MX} 480", INFO, 1.5, m="info")

# ── 3단계: metric 가중치 비교 ────────────────────────────────────
diamond(MX, 532, "3 metric 가중치 비교", "10.0.0.0/24 후보 2개", c=INFO)

# 3단계 오른쪽 갈래: 높은 metric 탈락 (eth1 metric 200)
d.path(f"M {MX+DW//2} 532 L {RX-120-8} 532", MUTED, 1.4, m="ar", dash="5 4")
d.t(536, 520, "metric 200", 12, SOFT, MONO)
rect_step(RX, 532, 240, 60, "후보 탈락 (eth1)", "높은 metric 값", c=RULE, dim=True)

# ── 3단계 채택 + table 200 합류점 (둘 다 neighbor 표로 진입) ─────────
PRE_MERGE_Y = 620
d.path(f"M {MX} 580 L {MX} {PRE_MERGE_Y-10}", OK, 1.5, m="ok")
d.t(MX - 12, 604, "metric 100 채택 · 192.168.0.1 (eth0)", 12, OK, KR, "end", 600)

# table 200 → 우회 통로 CORR_X → 합류점 (main 미조회, neighbor MAC 해석 필수)
d.path(f"M {RX+120} 244 L {CORR_X} 244 L {CORR_X} {PRE_MERGE_Y} L {MX+10} {PRE_MERGE_Y}", WARN, 1.5, m="warn")
d.t(612, PRE_MERGE_Y - 12, "main 미조회 · 다음 홉 192.168.0.254 (eth0)", 12, WARN, KR, "middle", 600)
d.o.append(f'<circle cx="{MX}" cy="{PRE_MERGE_Y}" r="4.5" fill="{INK}"/>')

# 합류점 → 4단계 neighbor 표 MAC 조회 (52px 길이 확보)
d.path(f"M {MX} {PRE_MERGE_Y+5} L {MX} 672", MUTED, 1.5, m="ar")

# ── 4단계: neighbor 표 MAC 해석 ─────────────────────────────────
diamond(MX, 724, "4 neighbor 표 MAC 조회", "다음 홉 IP → MAC 해석", c=OK)

# 4단계 오른쪽 갈래: STALE → 기존 MAC 송신 + ARP 재탐색 후 합류
d.path(f"M {MX+DW//2} 724 L {RX-120-8} 724", WARN, 1.5, m="warn")
d.t(536, 712, "STALE", 12, WARN, MONO, "middle", 600)
rect_step(RX, 724, 240, 60, "ARP 재탐색 예약", "기존 MAC으로 먼저 송신", c=WARN)

# 합류점 (type-flowchart: small filled ink dot r=4.5)
MERGE_Y = 824
d.path(f"M {MX} 772 L {MX} {MERGE_Y-10}", OK, 1.5, m="ok")
d.t(MX - 12, 800, "REACHABLE · 캐시 유효", 12, OK, KR, "end", 600)
d.path(f"M {RX} 754 L {RX} {MERGE_Y} L {MX+10} {MERGE_Y}", WARN, 1.5, m="warn")
d.o.append(f'<circle cx="{MX}" cy="{MERGE_Y}" r="4.5" fill="{INK}"/>')

# ── 최종 송신 타원 ──────────────────────────────────────────────
d.path(f"M {MX} {MERGE_Y+5} L {MX} 872", OK, 1.6, m="ok")
oval(MX, 902, 344, 52, "eth0 이더넷 프레임 송신", "다음 홉 MAC 채워 송신", c=OK, tc=OK)

d.legend(956, [("핵심 분기 (ip rule)", ACC), ("후보 좁힘 (main)", INFO),
               ("경로 채택 · REACHABLE", OK), ("별도 테이블 · STALE", WARN)])
d.save(str(Path(__file__).resolve().parent.parent / "02-02.routing-decision-flow.svg"))
print("ok 02-02.routing-decision-flow")
