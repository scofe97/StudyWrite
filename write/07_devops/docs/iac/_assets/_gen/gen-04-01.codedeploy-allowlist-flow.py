#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — AWS CodeDeploy EC2/ASG 배포 훅 진행 중 SSM Parameter Store 조회·allowlist 키 대조(미등록·누락 시 즉시 fail-closed 차단)·ApplicationStart·ValidateService 헬스체크 분기와 실패 시 자동 롤백 경로를 그린다. focal 은 allowlist 키 일치 판정 마름모 1곳.
"""04-01 CodeDeploy 훅 실행과 Parameter Store allowlist 차단·자동 롤백 흐름도.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
본문 근거: 04-01.Packer 불변 이미지·CodeDeploy 런타임 주입.md §3.
공식 근거: AWS CodeDeploy AppSpec 'hooks' section · Redeploy and roll back · AWS SSM Parameter Store.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def rounded_elbow(pts, r=8):
    out = [f"M {pts[0][0]} {pts[0][1]}"]
    for i in range(1, len(pts) - 1):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        dx1 = 0 if x1 == x0 else (1 if x1 > x0 else -1)
        dy1 = 0 if y1 == y0 else (1 if y1 > y0 else -1)
        dx2 = 0 if x2 == x1 else (1 if x2 > x1 else -1)
        dy2 = 0 if y2 == y1 else (1 if y2 > y1 else -1)
        ax, ay = x1 - dx1 * r, y1 - dy1 * r
        bx, by = x1 + dx2 * r, y1 + dy2 * r
        out.append(f"L {ax} {ay} Q {x1} {y1} {bx} {by}")
    out.append(f"L {pts[-1][0]} {pts[-1][1]}")
    return " ".join(out)


def diamond(d, cx, cy, rx, ry, stroke, fill_op="12", sw=1.2):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d.o.append(
        f'<polygon points="{pts}" fill="{stroke}{fill_op}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def oval(d, cx, y, w, h, stroke, fill_op="14", sw=1.2):
    r = h // 2
    d.o.append(
        f'<rect x="{cx - w // 2}" y="{y}" width="{w}" height="{h}" rx="{r}" '
        f'fill="{stroke}{fill_op}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def merge_dot(d, cx, cy, r=4):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK}"/>')


# ── 좌표 상수 (모든 좌표 4의 배수, W=920) ────────────────────────────────────
W = 920
CX_M = 280   # 주 배포 트랙 중심
CX_G = 520   # 실패 합류점 X
CX_R = 720   # 자동 롤백 트랙 중심

LEG_Y = 740
H = 784      # LEG_Y + 44 -> 하단 여유 20px >= 16px
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "FLOWCHART · 04-01",
    "CodeDeploy 훅과 allowlist 검증·자동 롤백 흐름",
    "배포 번들이 도착하면 BeforeInstall, Install, AfterInstall 순으로 진행하며 SSM Parameter Store 27종 파라미터를 allowlist 와 대조한다. 미등록 또는 누락 키가 있으면 exit 1 로 즉시 중단해 자동 롤백으로 분기하고, 통과 시 설정 렌더링과 ApplicationStart 뒤 ValidateService 헬스체크로 배포 성공 또는 자동 롤백을 결정한다.",
    lead="AfterInstall 의 allowlist 검사와 ValidateService 헬스체크 중 하나라도 실패하면 마지막 정상 번들로 자동 롤백합니다",
)

# ── 1. 연결선 (z-order 1: 도형 아래, 직각·둥근 모서리만 사용) ─────────────────
# Start(96..132) -> Step 1 BeforeInstall(164..212): 32px
d.arrow([(CX_M, 132), (CX_M, 162)], c=MUTED, m="ar", sw=1.4)

# Step 1(164..212) -> Step 2 AfterInstall(248..296): 36px (Install 내부 단계)
d.arrow([(CX_M, 212), (CX_M, 246)], c=INFO, m="info", sw=1.5)

# Step 2(248..296) -> Decision 1 allowlist(cy=368, ry=40 -> top=328, bot=408): 32px
d.arrow([(CX_M, 296), (CX_M, 326)], c=INFO, m="info", sw=1.5)

# Decision 1 -> Down(통과 · 렌더링) -> Step 3 ApplicationStart(444..492): 36px
d.arrow([(CX_M, 408), (CX_M, 442)], c=OK, m="ok", sw=1.5)

# Decision 1 -> Right(미등록·누락) -> Merge Dot(CX_G=520, 568)
d.path(rounded_elbow([(CX_M + 124, 368), (CX_G, 368), (CX_G, 562)], r=8), c=BAD, sw=1.5, m="bad")

# Step 3 ApplicationStart(444..492) -> Decision 2 ValidateService(cy=568, ry=40 -> top=528, bot=608): 36px
d.arrow([(CX_M, 492), (CX_M, 526)], c=INFO, m="info", sw=1.5)

# Decision 2 -> Down(통과) -> End Oval OK(660..704): 52px
d.arrow([(CX_M, 608), (CX_M, 658)], c=OK, m="ok", sw=1.6)

# Decision 2 -> Right(실패) -> Merge Dot(CX_G=520, 568): 110px (32*4=128 > 110)
d.arrow([(CX_M + 124, 568), (CX_G - 6, 568)], c=BAD, m="bad", sw=1.5)

# Merge Dot(520, 568) -> Step 4 자동 롤백(CX_R=720, y=568..620): elbow into top
d.path(rounded_elbow([(CX_G + 4, 568), (CX_R, 568), (CX_R, 586)], r=8), c=BAD, sw=1.5, m="bad")

# Step 4 자동 롤백(588..636) -> End Oval BAD(664..708): 28px (Wait: make 32px -> 584..632 to 664..708)
# Let's place Step 4 at y=580..628 and End Oval BAD at y=660..704!
# Recompute Merge -> Step 4: Merge at (520, 568) -> right to Step 4 left side!
# WAIT: even cleaner! Put Merge Dot at (CX_G=520, 568), Step 4 centered at (CX_R=720, cy=568 -> y=544..592)!
# Then Merge Dot (524, 568) -> Step 4 left edge (616, 568) is a straight 92px arrow, and Step 4 (592) -> End BAD (660) is 68px!
# Let's replace that elbow above cleanly!
d.o.pop()  # remove the temporary elbow line above

# Merge Dot(524, 568) -> Step 4 left(616, 568): 92px
d.arrow([(CX_G + 4, 568), (CX_R - 104, 568)], c=BAD, m="bad", sw=1.5)

# Step 4(544..592) -> End Oval BAD(660..704): 68px
d.arrow([(CX_R, 592), (CX_R, 658)], c=BAD, m="bad", sw=1.6)

# ── 2. 도형 (z-order 2: 타원=시작·종료, 사각형=단계, 마름모=분기, 점=합류) ────
# Start Oval
oval(d, CX_M, 96, 176, 36, MUTED, fill_op="16", sw=1.1)
d.t(CX_M, 119, "시작: 배포 번들", 13, INK, KR, "middle", 700)

# Step 1: BeforeInstall
d.tone(CX_M - 104, 164, 208, 48, INFO, r=6, op="12", sw=1.2)
d.t(CX_M, 185, "1 BeforeInstall", 13, INK, MONO, "middle", 600)
d.t(CX_M, 204, "설치 전 정리", 12, MUTED, KR, "middle")

# Step 2: AfterInstall
d.tone(CX_M - 104, 248, 208, 48, INFO, r=6, op="12", sw=1.2)
d.t(CX_M, 269, "2 AfterInstall", 13, INK, MONO, "middle", 600)
d.t(CX_M, 288, "SSM 27종 조회", 12, MUTED, KR, "middle")

# Decision 1: allowlist 일치? (Focal 1곳: ACC)
diamond(d, CX_M, 368, 124, 40, ACC, fill_op="1A", sw=1.6)
d.t(CX_M, 363, "3 allowlist 일치?", 13, ACC, KR, "middle", 700)
d.t(CX_M, 381, "승인 키 대조", 12, INK, KR, "middle")

# Step 3: ApplicationStart
d.tone(CX_M - 104, 444, 208, 48, INFO, r=6, op="12", sw=1.2)
d.t(CX_M, 465, "4 ApplicationStart", 13, INK, MONO, "middle", 600)
d.t(CX_M, 484, "문법 검증·재기동", 12, MUTED, KR, "middle")

# Decision 2: ValidateService (WARN)
diamond(d, CX_M, 568, 124, 40, WARN, fill_op="14", sw=1.3)
d.t(CX_M, 563, "5 ValidateService", 12, WARN, MONO, "middle", 700)
d.t(CX_M, 581, "헬스체크 OK?", 12, INK, KR, "middle")

# Merge Dot (r=4)
merge_dot(d, CX_G, 568, r=4)

# Step 4: 자동 롤백 (BAD)
d.tone(CX_R - 104, 544, 208, 48, BAD, r=6, op="14", sw=1.3)
d.t(CX_R, 565, "6 자동 롤백", 13, BAD, KR, "middle", 700)
d.t(CX_R, 584, "직전 정상 재배포", 12, INK, KR, "middle")

# Terminal Oval OK (y=660..704)
oval(d, CX_M, 660, 208, 44, OK, fill_op="18", sw=1.4)
d.t(CX_M, 680, "배포 성공", 13, OK, KR, "middle", 700)
d.t(CX_M, 697, "AllowTraffic", 11, INK, MONO, "middle")

# Terminal Oval BAD (y=660..704)
oval(d, CX_R, 660, 208, 44, BAD, fill_op="18", sw=1.4)
d.t(CX_R, 680, "이전 버전 복구", 13, BAD, KR, "middle", 700)
d.t(CX_R, 697, "새 Deployment ID", 11, INK, MONO, "middle")

# ── 3. 분기·단계 라벨 (세로 선은 start/end 정렬로 선과 이격) ─────────────────
d.t(CX_M + 12, 152, "DownloadBundle", 11, MUTED, MONO, "start", 600)
d.t(CX_M + 12, 234, "Install", 11, INFO, MONO, "start", 600)
d.t(CX_M + 12, 430, "3a 통과·렌더링", 12, OK, KR, "start", 600)
d.t(462, 356, "3b 미등록·누락", 12, BAD, KR, "middle", 600)
d.t(CX_M + 12, 638, "5a 통과", 12, OK, KR, "start", 600)
d.t(458, 556, "5b 실패", 12, BAD, KR, "middle", 600)

# ── 4. 범례 (LEG_Y=740, H=784 -> 아래 여백 20px >= 16px) ───────────────────
d.legend(
    LEG_Y,
    [
        ("키 검증 (Focal)", ACC),
        ("라이프사이클 훅", INFO),
        ("헬스 판정", WARN),
        ("검증 통과", OK),
        ("차단·자동 롤백", BAD),
    ],
)

out = ASSETS / "04-01.codedeploy-allowlist-flow.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
