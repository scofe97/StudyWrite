# 타입 스펙: type-flowchart
# 사실 출처: portal/server.go:37-46,889-926,956-1050, keyless_tls/relay/l4/clienthello.go:293-310
import pathlib
import sys

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 996
d = D(
    W, H,
    "PORTAL-TUNNEL · PUBLIC INGRESS FLOWCHART",
    "단일 포트(:18443) SNI 인그레스 분기와 슬롯 보호",
    "TCP 수락부터 128 pending 검사 슬롯, ClientHello 엿보기, API handoff, 1024 테넌트 슬롯, 리버스 브리지 분기",
    lead="전역 검사 슬롯 128개와 테넌트 슬롯 1024개를 분리해 테넌트 포화 시에도 컨트롤 플레인을 보호합니다",
)

def diamond(cx, cy, w, h, stroke=RULE, sw=1.1):
    pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{stroke}" stroke-width="{sw}"/>')

def oval(cx, cy, w, h, stroke=INFO, sw=1.2):
    d.box(cx - w / 2, cy - h / 2, w, h, fill=PAPER2, stroke=stroke, sw=sw, r=h / 2)

def rect_box(cx, cy, w, h, stroke=RULE, sw=1.0, r=6, fill=PAPER2):
    d.box(cx - w / 2, cy - h / 2, w, h, fill=fill, stroke=stroke, sw=sw, r=r)

CX = 304
RX = 676
DW, DH = 248, 72
RW = 184

# 시작: TCP 수락
oval(CX, 112, 232, 40, stroke=INFO, sw=1.2)
d.t(CX, 116, "시작: :18443 TCP 수락", 12, INK, fam=KR, weight=600)
d.arrow([(CX, 132), (CX, 176)], MUTED, "ar", 1.2)

# 1. 검사 슬롯 < 128
diamond(CX, 212, DW, DH)
d.t(CX, 216, "1 검사 슬롯 < 128?", 12, INK, fam=KR, weight=600)
d.arrow([(CX + DW / 2, 212), (RX - RW / 2, 212)], BAD, "bad", 1.2)
d.t((CX + DW / 2 + RX - RW / 2) / 2, 202, "128 초과", 12, BAD, fam=KR, weight=600)
rect_box(RX, 212, RW, 40, stroke=BAD, sw=1.1, r=6)
d.t(RX, 216, "Close (:962)", 12, BAD, fam=MONO, weight=600)

d.arrow([(CX, 248), (CX, 292)], OK, "ok", 1.2)
d.t(CX + 12, 274, "여유", 12, OK, fam=KR, anchor="start", weight=600)

# 2. ClientHello 엿보기
rect_box(CX, 316, DW, 48, stroke=RULE, sw=1.0, r=6)
d.t(CX, 312, "2 ClientHello 엿보기", 12, INK, fam=KR, weight=600)
d.t(CX, 330, "2초 · preloadedConn", 12, MUTED, fam=KR)
d.arrow([(CX, 340), (CX, 384)], MUTED, "ar", 1.2)

# 파싱 완료 분기
diamond(CX, 420, DW, DH)
d.t(CX, 424, "2초 내 TLS 파싱?", 12, INK, fam=KR, weight=600)
d.arrow([(CX + DW / 2, 420), (RX - RW / 2, 420)], BAD, "bad", 1.2)
d.t((CX + DW / 2 + RX - RW / 2) / 2, 410, "초과·비TLS", 12, BAD, fam=KR, weight=600)
rect_box(RX, 420, RW, 40, stroke=BAD, sw=1.1, r=6)
d.t(RX, 424, "Close (:971)", 12, BAD, fam=MONO, weight=600)

d.arrow([(CX, 456), (CX, 500)], OK, "ok", 1.2)
d.t(CX + 12, 482, "성공", 12, OK, fam=KR, anchor="start", weight=600)

# 3. 루트·캐시·빈 SNI 분기
diamond(CX, 536, DW, DH)
d.t(CX, 540, "3 루트·캐시·빈 SNI?", 12, INK, fam=KR, weight=600)
d.arrow([(CX + DW / 2, 536), (RX - RW / 2, 536)], INFO, "info", 1.2)
d.t((CX + DW / 2 + RX - RW / 2) / 2, 526, "localhost", 12, INFO, fam=MONO, weight=600)
rect_box(RX, 536, RW, 48, stroke=INFO, sw=1.2, r=6)
d.t(RX, 532, "API handoff (:986)", 12, INFO, fam=MONO, weight=600)
d.t(RX, 550, "로컬 홉 없음", 12, MUTED, fam=KR)

d.arrow([(CX, 572), (CX, 616)], OK, "ok", 1.2)
d.t(CX + 12, 598, "테넌트 SNI", 12, OK, fam=KR, anchor="start", weight=600)

# 4. 테넌트 슬롯 < 1024
diamond(CX, 652, DW, DH)
d.t(CX, 656, "4 테넌트 < 1024?", 12, INK, fam=KR, weight=600)
d.arrow([(CX + DW / 2, 652), (RX - RW / 2, 652)], BAD, "bad", 1.2)
d.t((CX + DW / 2 + RX - RW / 2) / 2, 642, "1024 초과", 12, BAD, fam=KR, weight=600)
rect_box(RX, 652, RW, 40, stroke=BAD, sw=1.1, r=6)
d.t(RX, 656, "Close (:996)", 12, BAD, fam=MONO, weight=600)

d.arrow([(CX, 688), (CX, 732)], OK, "ok", 1.2)
d.t(CX + 12, 714, "승격", 12, OK, fam=KR, anchor="start", weight=600)

# 5. 레지스트리 조회
diamond(CX, 768, DW, DH)
d.t(CX, 772, "5 레지스트리 일치?", 12, INK, fam=KR, weight=600)
d.arrow([(CX + DW / 2, 768), (RX - RW / 2, 768)], BAD, "bad", 1.2)
d.t((CX + DW / 2 + RX - RW / 2) / 2, 758, "미등록", 12, BAD, fam=KR, weight=600)
rect_box(RX, 768, RW, 40, stroke=BAD, sw=1.1, r=6)
d.t(RX, 772, "Close (:1006)", 12, BAD, fam=MONO, weight=600)

d.arrow([(CX, 804), (CX, 848)], ACC, "acc", 1.4)
d.t(CX + 12, 830, "일치", 12, ACC, fam=KR, anchor="start", weight=600)

# 6. Focal: bridgeLeaseConn
d.tone(CX - 148, 848, 296, 56, ACC, r=8, op="14", sw=1.4)
d.t(CX, 872, "6 bridgeLeaseConn (:1026)", 13, ACC, fam=MONO, weight=600)
d.t(CX, 892, "Issue(:1034) → 리버스 브리지", 12, MUTED, fam=KR)

d.legend(940, [
    ("정상 통과", OK),
    ("API 이관", INFO),
    ("브리지 종착", ACC),
    ("거절 · Close", BAD),
])

out_svg = str(_HERE.parent / "02-01.sni-ingress-flow.svg")
d.save(out_svg)
print(f"saved: {out_svg}")
