# 03-01 §5 xDS 순서 경쟁 — RDS 와 CDS 가 따로 도착할 때와 ADS 로 묶일 때.
# 본문: "Envoy가 RDS로 새 라우트를 받았는데 그 라우트가 가리키는 cluster foo 는 아직 CDS로 오지 않았다.
# CDS가 갱신될 때까지 라우팅 오류. ADS는 istiod가 단일 스트림으로 CDS를 먼저, RDS를 뒤에 보내 오류 구간을 없앤다."
# 타입 스펙: type-sequence — 주체 둘(xDS 서버 · Envoy) 사이의 시간순 메시지. 비교 프레임 하나에 두 구간.
#           coral 은 두 번째 구간의 마지막 상태 하나(Istio의 선택).
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, WARN, INFO, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 880, 572
d = Seq(W, H, "ISTIO IN ACTION · 03-01 §5",
        "RDS와 CDS가 따로 올 때와 ADS로 묶일 때",
        "위 구간: RDS(라우트)가 cluster foo 를 먼저 보내고 CDS(클러스터)가 뒤늦게 도착해 라우팅 오류가 납니다. "
        "아래 구간: istiod가 단일 ADS 스트림으로 CDS를 먼저, RDS를 뒤에 보내 오류 구간이 없습니다.",
        "istiod가 단일 ADS 스트림으로 클러스터(CDS)→라우트(RDS) 순서를 제어해 오류 구간을 없앱니다")

LX = d.lanes([("xDS 서버", "istiod · gRPC stream"), ("Envoy", "service proxy")], y0=104, lane_w=210)
XS, XE = LX["xDS 서버"], LX["Envoy"]

# 비교 프레임 좌표 (레일을 프레임 바닥에서 깔끔히 마감)
FX, FY, FH = XS - 68, 172, 328
FW = (XE + 116) - FX
d.rails(FY + FH)


def push(label, y, c=MUTED, mk="ar", dash=None):
    d.path(f"M {XS + 10} {y} L {XE - 12} {y}", c, 1.5, m=mk, dash=dash)
    d.t((XS + XE) / 2, y - 8, label, 12, c, KR)


def state(txt, y, c, w):
    # 불투명 PAPER 배경으로 뒤 세로 점선 레일 관통 차단
    d.o.append(f'<rect x="{XE - w / 2}" y="{y - 12}" width="{w}" height="24" rx="5" fill="{PAPER}"/>')
    d.o.append(f'<rect x="{XE - w / 2}" y="{y - 12}" width="{w}" height="24" rx="5" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
    d.t(XE, y + 4, txt, 12, c, KR)


# 비교 프레임
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="rgba(245,245,245,0.04)" stroke="rgba(245,245,245,0.22)" stroke-width="1"/>')
d.o.append(f'<rect x="{FX}" y="{FY}" width="48" height="22" rx="2" fill="{PAPER}" stroke="rgba(245,245,245,0.22)" stroke-width="1"/>')
d.t(FX + 24, FY + 15, "비교", 12, MUTED, KR, "middle", 600)
d.t(XS + 20, FY + 36, "[개별 스트림 2개 · RDS·CDS 따로 도착]", 12, MUTED, KR, "start")

push("RDS(라우트): route → cluster foo", 236, MUTED, "ar", "5 3")
state("foo 없음 → 라우팅 오류", 272, WARN, 192)
push("CDS(클러스터): cluster foo", 308, MUTED, "ar", "5 3")
state("지연 후 수렴", 340, MUTED, 104)

DIV = 364
d.line(FX + 8, DIV, FX + FW - 8, DIV, "rgba(245,245,245,0.20)", 1.0, "4 3")
d.t(XS + 20, DIV + 24, "[단일 스트림 1개 · ADS 순서 제어]", 12, INFO, KR, "start")

push("ADS: CDS(클러스터 foo)", 414, INFO, "info")
push("ADS: RDS(라우트 → foo)", 450, INFO, "info")
state("오류 구간 없이 수렴", 480, ACC, 176)

d.legend(524, [("오류 구간", WARN), ("단일 ADS 스트림", INFO), ("오류 없이 수렴(Istio)", ACC)])
d.save("03-01.xds-ordering.svg")
print("h 필요:", 524 + 22 + 16, " 실제:", H)
