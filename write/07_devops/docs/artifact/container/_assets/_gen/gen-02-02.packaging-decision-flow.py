# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
# 02-02.packaging-decision-flow — CI 권한·폐쇄망 통제·Cold Start·플랫폼팀 유무에 따른 JVM 패키징 결정 흐름
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 이상(kr-ratio >= 1.3%) 보장을 위한 로컬 래퍼."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            lw = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += int(lw) + 40


W, H = 960, 704
assert W % 4 == 0 and H % 4 == 0

d = D13(
    W,
    H,
    "CONTAINER · 02-02 FLOWCHART",
    "JVM 컨테이너 패키징 전략 선택 흐름",
    "CI 러너 보안 제약, OS·사내 CA·폐쇄망 통제 요구, Cold Start 최적화 필요 여부, 플랫폼팀 kpack 운영 유무로 Jib·Golden Dockerfile·CNB를 고르는 결정 흐름",
    lead="CI 권한 → OS·폐쇄망 통제 → Cold Start 최적화 → 플랫폼팀 운영 4단계 분기로 패키징 방식 결정",
)

CX = 208
DW = 156
DH = 28
BOX_X = 488
BOX_W = 452
BOX_H = 60
LABEL_X = (CX + DW + BOX_X) // 2

# Start oval
Y0 = 112
d.box(CX - 116, Y0 - 18, 232, 36, fill=PAPER2, stroke=RULE, sw=1.2, r=18)
d.t(CX, Y0 + 5, "시작: JVM 이미지 패키징", 13, INK, KR, "middle", 600)

# Start -> Q1
Y1 = 196
d.arrow([(CX, Y0 + 18), (CX, Y1 - DH)], MUTED, "ar", 1.3)

# Q1: PSS Restricted non-privileged Pod only?
d.o.append(f'<path d="M {CX} {Y1 - DH} L {CX + DW} {Y1} L {CX} {Y1 + DH} L {CX - DW} {Y1} Z" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1"/>')
d.t(CX, Y1 + 5, "1 빌드 Pod Restricted만?", 13, INK, KR, "middle")

# Q1 Yes -> Jib (INFO)
d.arrow([(CX + DW, Y1), (BOX_X - 2, Y1)], INFO, "info", 1.3)
d.t(LABEL_X, Y1 - 10, "예", 13, INFO, KR, "middle", 600)
d.tone(BOX_X, Y1 - BOX_H // 2, BOX_W, BOX_H, INFO, 6, "12", 1.2)
d.t(BOX_X + 16, Y1 - 6, "Jib (중앙 패치·CDS 필요면 kpack)", 14, INFO, KR, "start", 600)
d.t(BOX_X + 16, Y1 + 18, "비특권 Pod 무데몬 빌드 · kpack 은 전담팀 운영 전제", 13, MUTED, KR, "start")

# Q1 No -> Q2
Y2 = 292
d.arrow([(CX, Y1 + DH), (CX, Y2 - DH)], MUTED, "ar", 1.3)
d.t(CX + 16, (Y1 + DH + Y2 - DH) // 2 + 5, "아니오 (VM·전용 NS)", 13, MUTED, KR, "start")

# Q2: OS packages / internal CA / air-gap custom control?
d.o.append(f'<path d="M {CX} {Y2 - DH} L {CX + DW} {Y2} L {CX} {Y2 + DH} L {CX - DW} {Y2} Z" fill="{PAPER2}" stroke="{ACC}" stroke-width="1.3"/>')
d.t(CX, Y2 + 5, "2 OS·CA·폐쇄망 통제 필수?", 13, INK, KR, "middle")

# Q2 Yes -> BuildKit + Golden Dockerfile (FOCAL)
d.arrow([(CX + DW, Y2), (BOX_X - 2, Y2)], ACC, "acc", 1.5)
d.t(LABEL_X, Y2 - 10, "예", 13, ACC, KR, "middle", 600)
d.tone(BOX_X, Y2 - BOX_H // 2, BOX_W, BOX_H, ACC, 6, "18", 1.6)
d.t(BOX_X + 16, Y2 - 6, "BuildKit + Golden Dockerfile", 14, ACC, KR, "start", 600)
d.t(BOX_X + 16, Y2 + 18, "jarmode=tools · CDS·AOT · 사내 베이스 통제", 13, INK, KR, "start")

# Q2 No -> Q3
Y3 = 388
d.arrow([(CX, Y2 + DH), (CX, Y3 - DH)], MUTED, "ar", 1.3)
d.t(CX + 16, (Y2 + DH + Y3 - DH) // 2 + 5, "아니오", 13, MUTED, KR, "start")

# Q3: Always-on service prioritizing incremental build speed over Cold Start?
d.o.append(f'<path d="M {CX} {Y3 - DH} L {CX + DW} {Y3} L {CX} {Y3 + DH} L {CX - DW} {Y3} Z" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1"/>')
d.t(CX, Y3 + 5, "3 상시 구동 · 증분 속도 우선?", 13, INK, KR, "middle")

# Q3 Yes -> Jib (INFO)
d.arrow([(CX + DW, Y3), (BOX_X - 2, Y3)], INFO, "info", 1.3)
d.t(LABEL_X, Y3 - 10, "예", 13, INFO, KR, "middle", 600)
d.tone(BOX_X, Y3 - BOX_H // 2, BOX_W, BOX_H, INFO, 6, "12", 1.2)
d.t(BOX_X + 16, Y3 - 6, "Jib (Gradle · Maven 플러그인)", 14, INFO, KR, "start", 600)
d.t(BOX_X + 16, Y3 + 18, "Cold Start보다 증분 푸시 우선 · 비root UID 지정", 13, MUTED, KR, "start")

# Q3 No -> Q4
Y4 = 484
d.arrow([(CX, Y3 + DH), (CX, Y4 - DH)], MUTED, "ar", 1.3)
d.t(CX + 16, (Y3 + DH + Y4 - DH) // 2 + 5, "아니오 (Cold Start 단축)", 13, MUTED, KR, "start")

# Q4: Platform team operates kpack + custom Builder?
d.o.append(f'<path d="M {CX} {Y4 - DH} L {CX + DW} {Y4} L {CX} {Y4 + DH} L {CX - DW} {Y4} Z" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1"/>')
d.t(CX, Y4 + 5, "4 전담팀이 kpack 운영?", 13, INK, KR, "middle")

# Q4 Yes -> CNB (kpack, OK)
d.arrow([(CX + DW, Y4), (BOX_X - 2, Y4)], OK, "ok", 1.3)
d.t(LABEL_X, Y4 - 10, "예", 13, OK, KR, "middle", 600)
d.tone(BOX_X, Y4 - BOX_H // 2, BOX_W, BOX_H, OK, 6, "12", 1.2)
d.t(BOX_X + 16, Y4 - 6, "CNB (kpack · 중앙 Builder)", 14, OK, KR, "start", 600)
d.t(BOX_X + 16, Y4 + 18, "OS 자동 rebase · 빌드팩 갱신 재빌드 · SBOM", 13, MUTED, KR, "start")

# Q4 No -> Hybrid Golden DF (CI) / bootBuildImage (local)
Y5 = 580
d.arrow([(CX, Y4 + DH), (CX, Y5), (BOX_X - 2, Y5)], WARN, "warn", 1.3)
d.t(CX + 16, Y4 + DH + 24, "아니오 (소규모 팀)", 13, WARN, KR, "start")
d.tone(BOX_X, Y5 - BOX_H // 2, BOX_W, BOX_H, WARN, 6, "12", 1.2)
d.t(BOX_X + 16, Y5 - 6, "Golden Dockerfile · bootBuildImage 병행", 14, WARN, KR, "start", 600)
d.t(BOX_X + 16, Y5 + 18, "CI 는 BuildKit(CDS) · 로컬은 무Dockerfile 시제품", 13, MUTED, KR, "start")

LEG_Y = 644
d.legend(
    LEG_Y,
    [
        ("Jib 우선 (무데몬·증분)", INFO),
        ("Golden DF 통제 (핵심)", ACC),
        ("CNB · kpack 중앙 운영", OK),
        ("CI · 로컬 병행", WARN),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "02-02.packaging-decision-flow.svg")
d.save(out_path)
print("ok gen-02-02.packaging-decision-flow")
