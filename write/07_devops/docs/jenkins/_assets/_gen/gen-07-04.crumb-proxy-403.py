# 타입 스펙: type-data-flow
# 07-04 §2 리버스 프록시/Ingress 뒤 클라이언트 IP 변동 시 구 기본(IP 포함) 403 vs 2.555.1+ 기본(IP 제외) 200 상하 비교 흐름
"""07-04 리버스 프록시 뒤 Crumb 해시 계산(IP 포함 vs IP 제외) 비교 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-04.crumb-proxy-403.py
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
    SOFT,
    RULE,
    ACC,
    OK,
    WARN,
    BAD,
    INFO,
    KR,
    MONO,
)


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


class D2(D):
    """공용 dd.py 수정 없이 lead·범례 한글 13px 을 적용한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 24, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw


# 스펙 §2 기반 상하 비교 트랙 좌표 산출 (2레인 × 4단계, 모든 좌표 4의 배수)
W = 960
LABEL_X0 = 16
LABEL_COL_W = 120
LABEL_X1 = LABEL_X0 + LABEL_COL_W  # 136
LABEL_CX = LABEL_X0 + LABEL_COL_W // 2  # 76

COL_X0 = 152
NODE_W = 168
COL_GAP = 40
N_STEPS = 4
COLS = [COL_X0 + i * (NODE_W + COL_GAP) for i in range(N_STEPS)]  # 152, 360, 568, 776 -> right=944

START_Y = 104
HDR_Y = 120
Y_L0 = 172
H_L0 = 116
Y_SEP = Y_L0 + H_L0  # 288
SEP_H = 32
Y_L1 = Y_SEP + SEP_H  # 320
H_L1 = 116
Y_BOT = Y_L1 + H_L1  # 436

LEG_Y = Y_BOT + 24  # 460
H = LEG_Y + 48  # 508
assert W % 4 == 0 and H % 4 == 0

NODE_H = 76
BOX_L0_Y = Y_L0 + 20  # 192
BOX_L1_Y = Y_L1 + 20  # 340

STEPS = [
    ("01", "Crumb 발급", False),
    ("02", "POST 전송", False),
    ("03", "해시 재계산", True),  # 단일 focal step
    ("04", "필터 판정", False),
]


def col_cx(idx):
    return COLS[idx] + NODE_W // 2


def draw_step_header(d, idx, num, label, focal):
    cx = col_cx(idx)
    chip_w, chip_h = 36, 18
    chip_x = cx - chip_w // 2
    chip_y = HDR_Y + 4
    if focal:
        d.o.append(
            f'<rect x="{chip_x}" y="{chip_y}" width="{chip_w}" height="{chip_h}" rx="9" '
            f'fill="{ACC}28" stroke="{ACC}" stroke-width="1.2"/>'
        )
        d.t(cx, chip_y + 13, num, 11, ACC, MONO, "middle", 600)
        d.t(cx, HDR_Y + 39, label, 13, ACC, KR, "middle", 600)
    else:
        d.o.append(
            f'<rect x="{chip_x}" y="{chip_y}" width="{chip_w}" height="{chip_h}" rx="9" '
            f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>'
        )
        d.t(cx, chip_y + 13, num, 11, INK, MONO, "middle", 600)
        d.t(cx, HDR_Y + 39, label, 13, MUTED, KR, "middle", 600)


def draw_node(d, col_idx, y, title, sub1, sub2, color, focal=False):
    x = COLS[col_idx]
    cx = col_cx(col_idx)
    d.o.append(f'<rect x="{x}" y="{y}" width="{NODE_W}" height="{NODE_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, NODE_W, NODE_H, color, 6, "12", 1.1)
    t_col = ACC if focal else (WARN if color == WARN else (BAD if color == BAD else (OK if color == OK else INK)))
    s1_kr = is_kr(sub1)
    s2_kr = is_kr(sub2)
    d.t(cx, y + 24, title, 13, t_col, KR, "middle", 600)
    d.t(cx, y + 45, sub1, 13 if s1_kr else 11, MUTED, KR if s1_kr else MONO, "middle", 400)
    d.t(cx, y + 65, sub2, 13 if s2_kr else 11, t_col if (focal or color in (BAD, OK)) else MUTED, KR if s2_kr else MONO, "middle", 400)


d = D2(
    W,
    H,
    "JENKINS · DEFAULTCRUMBISSUER PROXY IP & 403 FLOW",
    "리버스 프록시 뒤 Crumb 해시 계산과 403 발생·통과 흐름",
    "외부 API 클라이언트가 리버스 프록시·Ingress 를 거쳐 Crumb 을 발급받은 뒤 다음 POST 요청에서 클라이언트 IP 가 "
    "IP A 에서 IP B 로 바뀔 때, 구 기본 경로(상단 A1~A3: user;IP A;S1 발급 후 user;IP B;S1 재계산 불일치로 403 No valid crumb 차단)와 "
    "2.555.1+ 코어 기본 경로(하단 B1~B3: user;S1 만 해시해 IP 변동과 무관하게 C1 일치로 200 OK 통과)를 상하 대조한 데이터 흐름",
    lead="2.555.1+ 코어는 기본 DefaultCrumbIssuer 에서 IP 를 빼므로 JCasC crumbIssuer 절을 지워도 프록시 연동이 유지됩니다",
)

# 시작 트리거
d.t(LABEL_X0, START_Y, "시작: 외부 클라이언트 · 리버스 프록시 · Jenkins POST", 13, INFO, KR, "start", 600)

# 1. 단계 헤더
for i, (num, label, focal) in enumerate(STEPS):
    draw_step_header(d, i, num, label, focal)

# 2. 레인 배경과 구분선
d.o.append(f'<rect x="{LABEL_X0}" y="{Y_L0}" width="{W - 32}" height="{H_L0}" fill="#F5F5F305"/>')
d.line(LABEL_X0, Y_L0, W - 16, Y_L0, RULE, 1.0)
d.line(LABEL_X0, Y_BOT, W - 16, Y_BOT, RULE, 1.0)
d.line(LABEL_X1, Y_L0, LABEL_X1, Y_BOT, RULE, 1.0)

# 중앙 구분띠 (좌우 분할 점선으로 중앙 텍스트 겹침 회피)
sep_mid_y = Y_SEP + SEP_H // 2  # 304
d.line(COL_X0, sep_mid_y, 336, sep_mid_y, ACC, 1.0, dash="5 4")
d.t(548, sep_mid_y + 4, "2.555.1+ 코어 기본 · IP 해시 제거 (사용자명·세션 ID만 사용)", 13, ACC, KR, "middle", 600)
d.line(760, sep_mid_y, 944, sep_mid_y, ACC, 1.0, dash="5 4")

# 3. 좌측 레인 라벨
d.t(LABEL_CX, Y_L0 + 42, "구 기본", 13, BAD, KR, "middle", 600)
d.t(LABEL_CX, Y_L0 + 64, "IP 포함", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_L0 + 84, "A1 ~ A3", 11, BAD, MONO, "middle", 600)

d.t(LABEL_CX, Y_L1 + 42, "2.555.1+ 기본", 13, OK, KR, "middle", 600)
d.t(LABEL_CX, Y_L1 + 64, "IP 제외 (ON)", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_L1 + 84, "B1 ~ B3", 11, OK, MONO, "middle", 600)

# 4. 화살표 및 경로 번호 (노드보다 먼저 배치, 직선·직각만 사용)
y0_mid = BOX_L0_Y + NODE_H // 2  # 230
y1_mid = BOX_L1_Y + NODE_H // 2  # 378

# Track A (구 기본 · IP 포함)
for idx, (tag, col, mk) in enumerate([("A1", WARN, "warn"), ("A2", BAD, "bad"), ("A3", BAD, "bad")]):
    x1 = COLS[idx] + NODE_W
    x2 = COLS[idx + 1]
    mx = (x1 + x2) // 2
    d.arrow([(x1, y0_mid), (x2 - 2, y0_mid)], col, mk, 1.5)
    d.t(mx, y0_mid - 14, tag, 11, col, MONO, "middle", 600)

# Track B (2.555.1+ 기본 · IP 제외 — B2 가 단일 focal 화살표)
for idx, (tag, col, mk, sw) in enumerate([
    ("B1", INFO, "info", 1.5),
    ("B2", ACC, "acc", 1.8),
    ("B3", OK, "ok", 1.5),
]):
    x1 = COLS[idx] + NODE_W
    x2 = COLS[idx + 1]
    mx = (x1 + x2) // 2
    d.arrow([(x1, y1_mid), (x2 - 2, y1_mid)], col, mk, sw)
    d.t(mx, y1_mid - 14, tag, 11, col, MONO, "middle", 600)

# 5. 노드 배치
# Track A (구 기본 · IP 포함)
draw_node(d, 0, BOX_L0_Y, "Crumb 발급 (IP A)", "user;IP A;S1", "hash -> C1", INFO)
draw_node(d, 1, BOX_L0_Y, "프록시 IP 변동", "POST · C1 · S1", "IP A -> IP B", WARN)
draw_node(d, 2, BOX_L0_Y, "IP 포함 재계산", "user;IP B;S1", "C2 != C1 불일치", BAD)
draw_node(d, 3, BOX_L0_Y, "403 요청 차단", "No valid crumb", "CrumbFilter 거부", BAD)

# Track B (2.555.1+ 기본 · IP 제외 — Col 2 단일 focal)
draw_node(d, 0, BOX_L1_Y, "Crumb 발급 (IP A)", "user;S1 (IP 제외)", "hash -> C1", INFO)
draw_node(d, 1, BOX_L1_Y, "프록시 IP 변동", "POST · C1 · S1", "IP A -> IP B", WARN)
draw_node(d, 2, BOX_L1_Y, "세션만 재계산", "user;S1 (IP 무시)", "C1 == C1 일치", ACC, focal=True)
draw_node(d, 3, BOX_L1_Y, "200 OK 통과", "Crumb 검증 성공", "POST 정상 처리", OK)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("발급·전달", INFO),
        ("프록시 IP 변동", WARN),
        ("IP 제외 재계산", ACC),
        ("403 차단", BAD),
        ("200 통과", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-04.crumb-proxy-403.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
