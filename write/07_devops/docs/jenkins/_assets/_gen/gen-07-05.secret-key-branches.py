# 타입 스펙: type-flowchart
# 07-05 §1 암호화 키 분리 보관·누락·일반 tar 동봉 유출의 3갈래 결과 대조 흐름도
"""07-05 암호화 키 처리 3갈래 결과 흐름도 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-05.secret-key-branches.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    PAPER2,
    INK,
    MUTED,
    RULE,
    ACC,
    OK,
    BAD,
    INFO,
    KR,
    MONO,
)

W, H = 960, 684
CX = W // 2  # 480

# 3갈래 열 배치 (모두 4의 배수)
COL_W = 272
COL_X = [24, 344, 664]  # 간격 48px, 우측 여백 24px
COL_CX = [x + COL_W // 2 for x in COL_X]  # 160, 480, 800

START_Y, START_H = 96, 48
DIA_CY, DIA_HW, DIA_HH = 216, 212, 48

R1_Y, R1_H = 320, 72
R2_Y, R2_H = 428, 72
R3_Y, R3_H = 536, 64

LEG_Y = 632


def draw_rect_node(d, x, y, w, h, lines, color, focal=False):
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, 6, "1C", 1.5)
        tc = ACC
    else:
        d.tone(x, y, w, h, color, 6, "14", 1.2)
        tc = color
    ys = [y + 22, y + 44, y + 62]
    for (txt, sz, is_kr, wt, is_title), ly in zip(lines, ys):
        col = tc if is_title else (INK if wt >= 500 else MUTED)
        d.t(cx, ly, txt, sz, col, KR if is_kr else MONO, "middle", wt)


def draw_oval_node(d, x, y, w, h, title, sub, color, focal=False):
    cx = x + w // 2
    r = 20
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, r, "1C", 1.6)
        tc = ACC
    else:
        d.tone(x, y, w, h, color, r, "14", 1.3)
        tc = color
    d.t(cx, y + 26, title, 14, tc, KR, "middle", 600)
    d.t(cx, y + 48, sub, 13, MUTED, KR, "middle", 400)


d = D(
    W,
    H,
    "JENKINS · SECRET KEY HANDLING OUTCOMES",
    "Jenkins 백업·복원 시 암호화 키 처리 3갈래 결과",
    "credentials.xml 암호문({AQAAAB...})을 복원하거나 아카이브가 유출될 때, "
    "금고 분리 보관·배치 시 정상 복호화 및 인증 성공, 키 누락 복원 시 Secret.decrypt()=null 및 fromString() 원문 래핑으로 "
    "기동 성공·첫 빌드 인증 실패, 일반 tar 동봉 유출 시 오프라인 전체 시크릿 평문 노출로 갈리는 흐름도",
    lead="키를 빼면 기동은 되지만 첫 빌드 인증이 조용히 실패하고, 일반 tar 에 묶으면 유출 시 전체 시크릿이 풀립니다",
)

# ── 1. 연결 화살표 (노드보다 먼저 그려 z-order 유지, 전부 직각) ──
# 시작 타원 -> 판별 마름모
d.arrow([(CX, START_Y + START_H), (CX, DIA_CY - DIA_HH - 2)], INFO, "info", 1.5)

# 갈래 1 (좌): 정상 분리 보관
d.arrow([(CX - DIA_HW, DIA_CY), (COL_CX[0], DIA_CY), (COL_CX[0], R1_Y - 2)], OK, "ok", 1.5)
d.t(208, DIA_CY - 12, "1 금고 분리 보관", 13, OK, KR, "middle", 600)

# 갈래 2 (중앙 · focal): 키 누락 복원
d.arrow([(CX, DIA_CY + DIA_HH), (CX, R1_Y - 2)], ACC, "acc", 1.6)
d.t(CX + 12, 296, "2 키 누락 복원", 13, ACC, KR, "start", 600)

# 갈래 3 (우): 일반 tar 동봉 유출
d.arrow([(CX + DIA_HW, DIA_CY), (COL_CX[2], DIA_CY), (COL_CX[2], R1_Y - 2)], BAD, "bad", 1.5)
d.t(752, DIA_CY - 12, "3 일반 tar 동봉", 13, BAD, KR, "middle", 600)

# 열 내부 세로 연결 화살표 (R1 -> R2 -> R3)
for idx, (col, mk, sw) in enumerate([(OK, "ok", 1.5), (ACC, "acc", 1.6), (BAD, "bad", 1.5)]):
    cx = COL_CX[idx]
    d.arrow([(cx, R1_Y + R1_H), (cx, R2_Y - 2)], col, mk, sw)
    d.arrow([(cx, R2_Y + R2_H), (cx, R3_Y - 2)], col, mk, sw)

# ── 2. 시작 타원 & 판별 마름모 ──
d.o.append(
    f'<rect x="{CX - 224}" y="{START_Y}" width="448" height="{START_H}" rx="20" '
    f'fill="{INFO}14" stroke="{INFO}" stroke-width="1.3"/>'
)
d.t(CX, START_Y + 29, "시작: credentials.xml ({AQAAAB...}) 복원 · 유출", 13.5, INK, KR, "middle", 600)

pts = f"{CX},{DIA_CY - DIA_HH} {CX + DIA_HW},{DIA_CY} {CX},{DIA_CY + DIA_HH} {CX - DIA_HW},{DIA_CY}"
d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.2"/>')
d.t(CX, DIA_CY - 6, "암호화 키 처리 방식", 13.5, INK, KR, "middle", 600)
d.t(CX, DIA_CY + 14, "master.key · hudson.util.Secret", 10, MUTED, MONO, "middle", 400)

# ── 3. 3갈래 노드 배치 ──
# 갈래 1: 정상 분리 보관 (OK)
draw_rect_node(
    d,
    COL_X[0],
    R1_Y,
    COL_W,
    R1_H,
    [
        ("금고 키 별도 배치", 13.5, True, 600, True),
        ("master.key · hudson.util.Secret", 10, False, 500, False),
        ("SecretBytes.KEY · chmod 600", 10, False, 400, False),
    ],
    OK,
)
draw_rect_node(
    d,
    COL_X[0],
    R2_Y,
    COL_W,
    R2_H,
    [
        ("Secret.decrypt() 성공", 13.5, True, 600, True),
        ("암호문 → 평문 복호화", 13, True, 500, False),
        ("자격증명 객체 정상 로드", 13, True, 400, False),
    ],
    OK,
)
draw_oval_node(d, COL_X[0], R3_Y, COL_W, R3_H, "기동 OK · 빌드 인증 OK", "권장 운영 · 복구와 기밀 충족", OK)

# 갈래 2: 키 누락 복원 (ACC focal)
draw_rect_node(
    d,
    COL_X[1],
    R1_Y,
    COL_W,
    R1_H,
    [
        ("secrets/ 없이 홈만 복원", 13.5, True, 600, True),
        ("config.xml · credentials.xml", 10.5, False, 500, False),
        ("복호화 키 부재", 13, True, 400, False),
    ],
    ACC,
    focal=True,
)
draw_rect_node(
    d,
    COL_X[1],
    R2_Y,
    COL_W,
    R2_H,
    [
        ("Secret.decrypt() = null", 12, False, 600, True),
        ("예외 없음 · fromString() 폴백", 13, True, 500, False),
        ("원문 {AQAAAB...} 그대로 래핑", 13, True, 400, False),
    ],
    ACC,
    focal=True,
)
draw_oval_node(
    d,
    COL_X[1],
    R3_Y,
    COL_W,
    R3_H,
    "기동 OK · 첫 빌드 인증 실패",
    "조용한 실패 · 복구 불가",
    ACC,
    focal=True,
)

# 갈래 3: 일반 tar 동봉 유출 (BAD)
draw_rect_node(
    d,
    COL_X[2],
    R1_Y,
    COL_W,
    R1_H,
    [
        ("일반 tar 에 키 동봉 유출", 13.5, True, 600, True),
        ("아카이브 + master.key", 13, True, 500, False),
        ("hudson.util.Secret 동시 노출", 13, True, 400, False),
    ],
    BAD,
)
draw_rect_node(
    d,
    COL_X[2],
    R2_Y,
    COL_W,
    R2_H,
    [
        ("오프라인 즉시 복호화", 13.5, True, 600, True),
        ("Controller 없이 키 추출", 13, True, 500, False),
        ("토큰·비밀번호 평문 해독", 13, True, 400, False),
    ],
    BAD,
)
draw_oval_node(d, COL_X[2], R3_Y, COL_W, R3_H, "전체 시크릿 평문 유출", "보안 위반 · 전체 키 폐기 필요", BAD)

# ── 4. 범례 ──
d.legend(
    LEG_Y,
    [
        ("판별 시작", INFO),
        ("정상 분리 복원", OK),
        ("키 누락 조용한 실패", ACC),
        ("키 동봉 평문 유출", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-05.secret-key-branches.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
