# 07-01 §1 — Falco 는 기동·리로드 시 rules_files 순서로 적재해 둔 규칙에 매 syscall 커널 이벤트를 대조해 출력 채널로 경보를 내보낸다.
# 본문 근거: 이 노트 ## 1. 「Falco로 이상 행위 잡기」.
# 검증 근거: falcosecurity/falco:0.45.2 이미지를 modern_ebpf 로 실행해 Terminal shell in container 와 Write below etc 경보가
#            override 한 출력으로 찍히고 file_output 이 /var/log/falco.log 에 덧붙는 것을 확인.
#            sandbox 파일 없이 Write below etc 를 override 하면 falco --validate 가 "no rule by that name already exists" 로 실패.
# 공식 근거: falco 0.45.2 falco.yaml 의 engine.kind·rules_files·*_output, falco-website overriding.md 의 적재 순서.
# 타입 스펙: type-data-flow — 기동·리로드 시 규칙 선적재 경로(점선)와 매 syscall 이벤트 처리 경로(실선)가 규칙 엔진(focal)에서 만나 로컬·외부 채널로 나가는 흐름.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 920 에서 모든 한글 라벨을 12px(1.30%) 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="72" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(w) + 36


# 결정론적 좌표 (2레인 × 4단계, W=920)
W = 920
LABEL_W = 92
COL_CX = [192, 392, 592, 804]
COL3_X = 704
NODE_W = 152
NODE_H = 60

HEADER_Y = 92
HEADER_H = 48
LANE0_Y = HEADER_Y + HEADER_H  # 140
LANE0_H = 140
LANE1_Y = LANE0_Y + LANE0_H    # 280
LANE1_H = 132
LANE_BOT = LANE1_Y + LANE1_H   # 412
LEGEND_Y = LANE_BOT + 20       # 432
H = LEGEND_Y + 48              # 480
assert W % 4 == 0 and H % 4 == 0

NODE_Y0 = 204
NODE_Y1 = 332


def node_rect(lane, step):
    x = COL_CX[step] - NODE_W // 2
    y = NODE_Y0 if lane == 0 else NODE_Y1
    return x, y, NODE_W, NODE_H


d = D12(
    W, H,
    "CKS STUDY GUIDE · 07-01 §1",
    "Falco 이벤트와 규칙 합류 흐름",
    "하단 점선 구획에서 Falco 기동·리로드 시 falco_rules.yaml 위에 falco_rules.local.yaml 의 override 를 "
    "미리 적재해 두고, 상단 실선 경로에서 컨테이너 프로세스의 openat·execve 시스템 콜이 발생할 때마다 "
    "modern_ebpf 드라이버가 규칙 엔진으로 보내 condition 대조 후 stdout·falco.log·syslog·http(웹훅)으로 경보를 내보내는 흐름이다.",
    "기동·리로드 때 적재한 규칙을 엔진에 올려 두고, 매 syscall 이벤트를 대조해 경보를 냅니다",
)

# 레인 배경·구분선 (모두 sw=0.9)
d.o.append(f'<rect x="12" y="{LANE0_Y}" width="{COL3_X - 12}" height="{LANE0_H}" fill="{INK}05"/>')
d.line(12, LANE0_Y, COL3_X, LANE0_Y, RULE, 0.9)
d.line(12, LANE1_Y, COL3_X, LANE1_Y, RULE, 0.9)
d.line(12, LANE_BOT, COL3_X, LANE_BOT, RULE, 0.9)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_BOT, RULE, 0.9)

# Col 3 출력 영역 구분
d.o.append(f'<rect x="{COL3_X}" y="{LANE0_Y}" width="{W - 12 - COL3_X}" height="{LANE_BOT - LANE0_Y}" fill="{OK}08"/>')
d.line(COL3_X, HEADER_Y, COL3_X, LANE_BOT, RULE, 0.9)
d.line(COL3_X, LANE0_Y, W - 12, LANE0_Y, RULE, 0.9)
d.line(COL3_X, LANE_BOT, W - 12, LANE_BOT, RULE, 0.9)

# 하단 RULES 기동·리로드 시 선적재 점선 구획 (Col 0~1)
RZ_X, RZ_Y, RZ_W, RZ_H = 104, 292, 376, 108
d.o.append(
    f'<rect x="{RZ_X}" y="{RZ_Y}" width="{RZ_W}" height="{RZ_H}" rx="8" '
    f'fill="{WARN}08" stroke="{WARN}" stroke-width="1.0" stroke-dasharray="5 4"/>'
)
d.t(RZ_X + 12, RZ_Y + 20, "기동 · 리로드 시 선적재 (매 이벤트 아님)", 12, WARN, KR, "start", 600)

# 단계 헤더 칩 (01~04, 03 focal)
STEPS = [
    ("01", "발생 · 원본 규칙", False),
    ("02", "수집 · override", False),
    ("03", "규칙 엔진", True),
    ("04", "경보 출력", False),
]
for j, (num, label, is_focal) in enumerate(STEPS):
    cx = COL_CX[j]
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - 20, HEADER_Y + 2, 40, 18, fill, stroke, sw=1.1 if is_focal else 0.8, r=9)
    d.t(cx, HEADER_Y + 15, num, 11, ACC if is_focal else INK, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 38, label, 13, ACC if is_focal else MUTED, KR, "middle", 600 if is_focal else 400)

# 레인 라벨
d.t(52, NODE_Y0 + NODE_H // 2 - 4, "EVENT", 11, INFO, MONO, "middle", 600)
d.t(52, NODE_Y0 + NODE_H // 2 + 14, "매 syscall", 12, MUTED, KR, "middle")

d.t(52, NODE_Y1 + NODE_H // 2 - 4, "RULES", 11, WARN, MONO, "middle", 600)
d.t(52, NODE_Y1 + NODE_H // 2 + 14, "기동·리로드", 12, MUTED, KR, "middle")

# 시작 요청 트리거 배지 (Col 0 상단, 컨테이너 프로세스와 화살표로 직접 연결)
c0x = COL_CX[0]
TRIG_Y, TRIG_H = 148, 28
d.box(c0x - 92, TRIG_Y, 184, TRIG_H, PAPER2, INFO, sw=1.1, r=14)
d.t(c0x, TRIG_Y + 18, "시작: 컨테이너 syscall 호출", 12, INFO, KR, "middle", 600)

# 화살표 (노드보다 먼저 그린다 — z-order 규약, 직각 전용, 교차 0)
e0 = node_rect(0, 0)
e1 = node_rect(0, 1)
r0 = node_rect(1, 0)
r1 = node_rect(1, 1)
eng = node_rect(0, 2)
out0 = node_rect(0, 3)
out1 = node_rect(1, 3)

y_l0 = e0[1] + e0[3] // 2  # 234
y_l1 = r0[1] + r0[3] // 2  # 362

# 시작 알약 -> 컨테이너 프로세스
d.arrow([(c0x, TRIG_Y + TRIG_H), (c0x, e0[1] - 2)], INFO, m="info", sw=1.4)

# 1: (0,0) -> (0,1)
d.arrow([(e0[0] + e0[2], y_l0), (e1[0] - 2, y_l0)], INFO, m="info", sw=1.4)
d.t((e0[0] + e0[2] + e1[0]) // 2, y_l0 - 10, "1", 11, INFO, MONO, "middle", 600)

# 2: (0,1) -> (0,2)
d.arrow([(e1[0] + e1[2], y_l0), (eng[0] - 2, y_l0)], INFO, m="info", sw=1.4)
d.t((e1[0] + e1[2] + eng[0]) // 2, y_l0 - 10, "2", 11, INFO, MONO, "middle", 600)

# R1 (점선, 기동·리로드 시 규칙 덮어쓰기): (1,0) -> (1,1)
d.arrow([(r0[0] + r0[2], y_l1), (r1[0] - 2, y_l1)], WARN, m="warn", sw=1.4, dash="4 3")
d.t((r0[0] + r0[2] + r1[0]) // 2, y_l1 - 10, "R1", 11, WARN, MONO, "middle", 600)

# R2 (점선 focal, 기동·리로드 시 엔진 적재): (1,1) right -> eng bottom-left
x_r2 = COL_CX[2] - 24  # 568
d.arrow([(r1[0] + r1[2], y_l1), (x_r2, y_l1), (x_r2, eng[1] + eng[3] + 2)], ACC, m="acc", sw=1.6, dash="4 3")
d.t((r1[0] + r1[2] + x_r2) // 2, y_l1 - 10, "R2 선적재", 12, ACC, KR, "middle", 600)

# 3a: (0,2) -> (0,3) (eng 우측 668 ~ COL3_X 704 사이 중앙 686 배치, 양쪽 여백 확보)
d.arrow([(eng[0] + eng[2], y_l0), (out0[0] - 2, y_l0)], OK, m="ok", sw=1.4)
d.t((eng[0] + eng[2] + COL3_X) // 2, y_l0 - 10, "3a", 11, OK, MONO, "middle", 600)

# 3b: (0,2) bottom-right -> (1,3) left (x_r2 와 48px 이격, 교차 0)
x_3b = COL_CX[2] + 24  # 616
d.arrow([(x_3b, eng[1] + eng[3]), (x_3b, y_l1), (out1[0] - 2, y_l1)], OK, m="ok", sw=1.4)
d.t((x_3b + COL3_X) // 2, y_l1 - 10, "3b", 11, OK, MONO, "middle", 600)

# 노드 그리기 (한글 12~13px, ASCII mono 10~11px)
NODES = [
    (0, 0, "컨테이너 프로세스", "openat · execve", INFO, False, True, 11),
    (0, 1, "커널 드라이버", "modern_ebpf", INFO, False, True, 11),
    (1, 0, "기본 규칙 파일", "falco_rules.yaml", INFO, False, True, 11),
    (1, 1, "로컬 override", "falco_rules.local.yaml", WARN, False, True, 10),
    (0, 2, "규칙 엔진", "condition 대조", ACC, True, False, 12),
    (0, 3, "로컬 출력", "stdout · falco.log", OK, False, True, 11),
    (1, 3, "외부 출력", "syslog · http(웹훅)", OK, False, False, 12),
]
for lane, step, title, sub, col, is_focal, sub_mono, sub_sz in NODES:
    nx, ny, nw, nh = node_rect(lane, step)
    cx = nx + nw // 2
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{PAPER}"/>')
    d.tone(nx, ny, nw, nh, col, r=6, op="18" if is_focal else "12", sw=1.5 if is_focal else 1.1)
    d.t(cx, ny + 25, title, 13, ACC if is_focal else INK, KR, "middle", 600)
    d.t(cx, ny + 46, sub, sub_sz, MUTED, MONO if sub_mono else KR, "middle")

d.legend(
    LEGEND_Y,
    [
        ("매 syscall 이벤트", INFO),
        ("기동·리로드 규칙", WARN),
        ("규칙 엔진 매칭", ACC),
        ("경보 출력 채널", OK),
    ],
)
d.save("07-01.falco-event-path.svg")
