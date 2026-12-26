# 07-01 §3 — API 요청은 audit-policy.yaml 첫 일치 규칙으로 4단계 수준이 정해진 뒤, 전역·규칙별 omitStages 합집합 필터를 거쳐 로그·웹훅 백엔드로 전달된다.
# 본문 근거: 이 노트 ## 3. 「감사 로그로 접근 기록하기」 및 정본 docs/kubernetes/security/05-01.
# 검증 근거: kind v1.35.0 에서 정답 3 의 정책으로 ConfigMap·Secret 은 Metadata(본문 없음), Service 는 Request(요청 본문만), 파드는 RequestResponse(요청·응답 본문)로 남고
#            nodes·namespaces 요청은 이벤트가 없으며 RequestReceived 이벤트도 없음.
# 공식 근거: kubernetes.io 감사 문서의 Audit policy·Audit backends 절, apiserver-audit.v1 의 Policy(전역·규칙별 omitStages 합집합), kube-apiserver 기본 모드(blocking/batch).
# 타입 스펙: type-data-flow — 공통 정책 판정(01, focal) · 4수준 분기 레인(02) · 공통 단계 필터(03) · 독립 백엔드(04)로 수준 레인과 공통 구역을 분리한 데이터 흐름.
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
            x += int(w) + 38


# 결정론적 좌표 (4개 구역 열: 공통 정책 · 4수준 레인 · 공통 단계 필터 · 독립 백엔드, W=920)
W = 920
Z0_X, Z1_X, Z2_X, Z3_X, Z_END = 16, 248, 468, 692, 904
COL_CX = [
    (Z0_X + Z1_X) // 2,  # 132
    (Z1_X + Z2_X) // 2,  # 358
    (Z2_X + Z3_X) // 2,  # 580
    (Z3_X + Z_END) // 2, # 798
]
POL_CX = 114  # 우측 분기 통로(x=206..248) 확보용 Col 0 중심

HEADER_Y = 92
HEADER_H = 48
BODY_Y0 = HEADER_Y + HEADER_H  # 140
ROW_H = 84
N_LEVELS = 4
BODY_BOT = BODY_Y0 + N_LEVELS * ROW_H + 20  # 496 (하단 구역 라벨 여백 포함)
LEGEND_Y = BODY_BOT + 20  # 516
H = LEGEND_Y + 48  # 564
assert W % 4 == 0 and H % 4 == 0

YM = [BODY_Y0 + k * ROW_H + ROW_H // 2 for k in range(N_LEVELS)]  # [182, 266, 350, 434]

d = D12(
    W, H,
    "CKS STUDY GUIDE · 07-01 §3",
    "감사 정책 첫 일치 판정과 수준별 기록",
    "kube-apiserver API 요청이 audit-policy.yaml 의 첫 일치 규칙에서 None·Metadata·Request·RequestResponse 네 수준으로 분기하고, "
    "None 은 폐기되며 나머지 세 수준이 전역·규칙별 omitStages 합집합 필터(RequestReceived 생략, ResponseComplete 기록)를 거쳐 "
    "수준과 독립으로 로그 백엔드(blocking 기본)와 웹훅 백엔드(batch 기본)에 기록되는 데이터 흐름이다.",
    "첫 일치 규칙으로 수준을 정한 뒤 전역·규칙별 omitStages 를 걸러 로그·웹훅 백엔드로 기록합니다",
)

# 구역 배경 (01 공통 정책, 02 4수준 레인, 03 공통 단계 필터, 04 독립 백엔드)
d.o.append(f'<rect x="{Z0_X}" y="{BODY_Y0}" width="{Z1_X - Z0_X}" height="{BODY_BOT - BODY_Y0}" fill="{INK}04"/>')
for k in range(N_LEVELS):
    ry = BODY_Y0 + k * ROW_H
    if k % 2 == 0:
        d.o.append(f'<rect x="{Z1_X}" y="{ry}" width="{Z2_X - Z1_X}" height="{ROW_H}" fill="{INK}06"/>')
    if k > 0:
        d.line(Z1_X, ry, Z2_X, ry, RULE, 0.9)
d.o.append(f'<rect x="{Z2_X}" y="{BODY_Y0}" width="{Z3_X - Z2_X}" height="{BODY_BOT - BODY_Y0}" fill="{INFO}06"/>')
d.o.append(f'<rect x="{Z3_X}" y="{BODY_Y0}" width="{Z_END - Z3_X}" height="{BODY_BOT - BODY_Y0}" fill="{INFO}0B"/>')

# 구역 경계선 (모두 sw=0.9)
d.line(Z0_X, BODY_Y0, Z_END, BODY_Y0, RULE, 0.9)
d.line(Z0_X, BODY_BOT, Z_END, BODY_BOT, RULE, 0.9)
for zx in (Z1_X, Z2_X, Z3_X):
    d.line(zx, HEADER_Y, zx, BODY_BOT, RULE, 0.9)

# 구역 하단 역할 캡션 (수준 레인 밖 공통·독립 구역 명시)
d.t(COL_CX[0], BODY_BOT - 12, "공통 정책 관문", 12, MUTED, KR, "middle")
d.t(COL_CX[2], BODY_BOT - 12, "기록 대상만 통과", 12, MUTED, KR, "middle")
d.t(COL_CX[3], BODY_BOT - 12, "동시 활성 · 수준 무관", 12, MUTED, KR, "middle")

# 단계 헤더 칩 (01~04, 01 focal)
STEPS = [
    ("01", "첫 일치 판정", True),
    ("02", "수준 분기", False),
    ("03", "단계 필터", False),
    ("04", "백엔드 전달", False),
]
for j, (num, label, is_focal) in enumerate(STEPS):
    cx = COL_CX[j]
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - 20, HEADER_Y + 2, 40, 18, fill, stroke, sw=1.1 if is_focal else 0.8, r=9)
    d.t(cx, HEADER_Y + 15, num, 11, ACC if is_focal else INK, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 38, label, 13, ACC if is_focal else MUTED, KR, "middle", 600 if is_focal else 400)

# 시작 요청 트리거 배지 (Col 0 좌측 상단, 2a 우측 통로 x=212 와 완전 분리)
TRIG_W, TRIG_H, TRIG_Y = 180, 28, 160
d.box(POL_CX - TRIG_W // 2, TRIG_Y, TRIG_W, TRIG_H, PAPER2, INFO, sw=1.1, r=14)
d.t(POL_CX, TRIG_Y + 18, "시작: kube-apiserver 요청", 12, INFO, KR, "middle", 600)

# 노드 좌표 정의
n_pol  = (POL_CX - 78, 232, 156, 68)           # x=36..192, y=232..300 (cy=266 == YM[1])
n_none = (COL_CX[1] - 88, YM[0] - 30, 176, 60) # x=270..446
n_meta = (COL_CX[1] - 88, YM[1] - 30, 176, 60)
n_req  = (COL_CX[1] - 88, YM[2] - 30, 176, 60)
n_full = (COL_CX[1] - 88, YM[3] - 30, 176, 60)
n_stg  = (COL_CX[2] - 90, 294, 180, 76)        # x=490..670, y=294..370 (4b 와 충분한 수직 여백)
n_log  = (COL_CX[3] - 84, 196, 168, 72)        # x=714..882, cy=232
n_wh   = (COL_CX[3] - 84, 376, 168, 72)        # x=714..882, cy=412

# 화살표 (노드보다 먼저 그린다 — z-order 규약, 직각 전용, 교차 0)
# 1: 시작 배지 -> 첫 일치 판정
d.arrow([(POL_CX, TRIG_Y + TRIG_H), (POL_CX, n_pol[1] - 2)], INFO, m="info", sw=1.4)
d.t(POL_CX + 12, (TRIG_Y + TRIG_H + n_pol[1]) // 2 + 4, "1", 11, INFO, MONO, "start", 600)

# 2a: 정책 우측 상단 -> 우측 통로(x=214) -> None (시작 배지 우측 끝 204 와 10px 이격, 교차 0)
x_2a = 214
d.arrow([(n_pol[0] + n_pol[2], n_pol[1] + 16), (x_2a, n_pol[1] + 16), (x_2a, YM[0]), (n_none[0] - 2, YM[0])], MUTED, m="ar", sw=1.3, dash="4 3")
d.t((x_2a + Z1_X) // 2, YM[0] - 10, "2a", 11, MUTED, MONO, "middle", 600)

# 2b: 정책 우측 -> Metadata
d.arrow([(n_pol[0] + n_pol[2], YM[1]), (n_meta[0] - 2, YM[1])], OK, m="ok", sw=1.5)
d.t((x_2a + Z1_X) // 2, YM[1] - 10, "2b", 11, OK, MONO, "middle", 600)

# 2c: 정책 하단 우측 -> Request
x_2c = POL_CX + 32  # 146
d.arrow([(x_2c, n_pol[1] + n_pol[3]), (x_2c, YM[2]), (n_req[0] - 2, YM[2])], WARN, m="warn", sw=1.4)
d.t((x_2c + Z1_X) // 2, YM[2] - 10, "2c", 11, WARN, MONO, "middle", 600)

# 2d: 정책 하단 좌측 -> RequestResponse (x_2c 와 64px 이격, 교차 0)
x_2d = POL_CX - 32  # 82
d.arrow([(x_2d, n_pol[1] + n_pol[3]), (x_2d, YM[3]), (n_full[0] - 2, YM[3])], BAD, m="bad", sw=1.4)
d.t((x_2c + Z1_X) // 2, YM[3] - 10, "2d", 11, BAD, MONO, "middle", 600)

# 3: 기록 대상(Metadata·Request·RequestResponse) 합류 버스 -> omitStages 단계 필터
bus_x = n_meta[0] + n_meta[2] + 12  # 458 (Z2_X=468 왼쪽 10px)
for r in (n_meta, n_req, n_full):
    ry = r[1] + r[3] // 2
    d.line(r[0] + r[2], ry, bus_x, ry, INFO, 1.4)
d.line(bus_x, YM[1], bus_x, YM[3], INFO, 1.4)
d.arrow([(bus_x, YM[2]), (n_stg[0] - 2, YM[2])], INFO, m="info", sw=1.4)
d.t((Z2_X + n_stg[0]) // 2, YM[2] - 10, "3", 11, INFO, MONO, "middle", 600)

# 4a: 단계 필터 상단 -> 로그 백엔드
y_log = n_log[1] + n_log[3] // 2  # 232
d.arrow([(COL_CX[2], n_stg[1]), (COL_CX[2], y_log), (n_log[0] - 2, y_log)], INFO, m="info", sw=1.4)
d.t((COL_CX[2] + Z3_X) // 2, y_log - 10, "4a", 11, INFO, MONO, "middle", 600)

# 4b: 단계 필터 하단 -> 웹훅 백엔드 (n_stg 하단 370 에서 42px 아래 y=412)
y_wh = n_wh[1] + n_wh[3] // 2  # 412
d.arrow([(COL_CX[2], n_stg[1] + n_stg[3]), (COL_CX[2], y_wh), (n_wh[0] - 2, y_wh)], INFO, m="info", sw=1.4)
d.t((COL_CX[2] + Z3_X) // 2, y_wh - 10, "4b", 11, INFO, MONO, "middle", 600)


# 노드 그리기
def draw_node(rect, col, op, sw, lines):
    nx, ny, nw, nh = rect
    cx = nx + nw // 2
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{PAPER}"/>')
    d.tone(nx, ny, nw, nh, col, r=6, op=op, sw=sw)
    for dy, txt, sz, fill, fam, wt in lines:
        d.t(cx, ny + dy, txt, sz, fill, fam, "middle", wt)


draw_node(n_pol, ACC, "18", 1.5, [
    (26, "audit-policy.yaml", 11, ACC, MONO, 600),
    (48, "rules 위→아래 첫 일치", 12, INK, KR, 600),
])
draw_node(n_none, SOFT, "12", 1.0, [
    (24, "None", 12, MUTED, MONO, 600),
    (46, "폐기 · 기록 없음", 12, MUTED, KR, 400),
])
draw_node(n_meta, OK, "12", 1.1, [
    (24, "Metadata", 12, OK, MONO, 600),
    (46, "사용자 · 동사 · 리소스", 12, INK, KR, 400),
])
draw_node(n_req, WARN, "12", 1.1, [
    (24, "Request", 12, WARN, MONO, 600),
    (46, "+ 요청 본문 추가", 12, INK, KR, 400),
])
draw_node(n_full, BAD, "14", 1.1, [
    (24, "RequestResponse", 11, BAD, MONO, 600),
    (46, "+ 요청 · 응답 본문", 12, INK, KR, 400),
])
draw_node(n_stg, INFO, "12", 1.1, [
    (24, "omitStages (전역 ∪ 규칙별)", 12, INK, KR, 600),
    (45, "RequestReceived 생략", 12, MUTED, KR, 400),
    (64, "ResponseComplete 기록", 12, MUTED, KR, 400),
])
draw_node(n_log, INFO, "12", 1.1, [
    (22, "로그 백엔드", 13, INK, KR, 600),
    (42, "blocking (기본)", 12, INFO, KR, 600),
    (60, "audit.log (JSONlines)", 10, MUTED, MONO, 400),
])
draw_node(n_wh, INFO, "12", 1.1, [
    (22, "웹훅 백엔드", 13, INK, KR, 600),
    (42, "batch (기본)", 12, INFO, KR, 600),
    (60, "원격 HTTP API 전송", 12, MUTED, KR, 400),
])

d.legend(
    LEGEND_Y,
    [
        ("첫 일치 판정", ACC),
        ("단계·백엔드", INFO),
        ("Metadata", OK),
        ("Request", WARN),
        ("RequestResponse", BAD),
    ],
)
d.save("07-01.audit-level-path.svg")
