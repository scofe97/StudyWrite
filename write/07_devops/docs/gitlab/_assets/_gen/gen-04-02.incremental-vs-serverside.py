# 타입 스펙: type-data-flow
# 04-02 §5 일반 tar 증분 백업(호스트 디스크 경유·자립형 tar) vs Gitaly 서버 사이드 증분(go_cloud_url 직송·개별 객체 사슬) 비교 흐름
"""04-02 일반 tar 증분 vs Gitaly 서버 사이드 증분 비교 흐름도 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-02.incremental-vs-serverside.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)과 전체 폭 범례 구분선을 지키는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 16, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 32 + tw


W = 1000

# 좌측 트랙 라벨 + 4단계 열 (모두 4의 배수)
LABEL_X1 = 140
LABEL_CX = 78

COLS = [
    (152, 224, "01 TRIGGER"),
    (412, 160, "02 UNPACK / BUNDLE"),
    (608, 160, "03 RPC / UPLOAD"),
    (804, 180, "04 OUTPUT & CHAIN"),
]

HDR_Y = 108
Y_T0 = 124
H_T0 = 132
Y_T1 = Y_T0 + H_T0  # 256
H_T1 = 204
Y_BOT = Y_T1 + H_T1  # 460

LEG_Y = Y_BOT + 24  # 484
H = LEG_Y + 48  # 532

BOX_H = 68


def col_box(idx):
    x, w, _ = COLS[idx]
    return x, w, x + w // 2


def draw_node(d, col_idx, y, title, sub, color, h=BOX_H, focal=False, title_kr=True, sub_kr=True, sub2=None, sub2_kr=False):
    x, w, cx = col_box(col_idx)
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, 6, "1C", 1.6)
    else:
        d.tone(x, y, w, h, color, 6, "12", 1.1)
    t_fam = KR if title_kr else MONO
    s_fam = KR if sub_kr else MONO
    t_col = ACC if focal else (WARN if color == WARN else (BAD if color == BAD else INK))
    if sub2:
        s2_fam = KR if sub2_kr else MONO
        d.t(cx, y + 20, title, 13 if title_kr else 12, t_col, t_fam, "middle", 600)
        d.t(cx, y + 39, sub, 13 if sub_kr else 11, MUTED, s_fam, "middle", 400)
        d.t(cx, y + 56, sub2, 13 if sub2_kr else 11, MUTED, s2_fam, "middle", 400)
    else:
        d.t(cx, y + h // 2 - 5, title, 13 if title_kr else 12, t_col, t_fam, "middle", 600)
        d.t(cx, y + h // 2 + 16, sub, 13 if sub_kr else 11, MUTED, s_fam, "middle", 400)


d = D13(
    W,
    H,
    "GITLAB · INCREMENTAL TAR VS GITALY SERVER-SIDE BACKUP",
    "일반 tar 증분 백업과 Gitaly 서버 사이드 증분 백업 흐름 비교",
    "기존 일반 tar 증분 경로(A1~A3)는 호스트 디스크에 이전 tar 를 먼저 풀고(A1) Gitaly 에서 변경분을 RPC 로 수집·병합한 뒤(A2) 자립형 tar 로 다시 묶으며(A3), 개선 서버 사이드 증분 경로(B1~B3)는 BackupRepository RPC 로 Gitaly 가 로컬 증분 번들을 만들고(B1) 호스트를 우회해 go_cloud_url 객체 저장소로 직접 올려(B2) 개별 증분 사슬을 형성하는 차이(B3)",
    lead="시작: INCREMENTAL=yes 실행 시 REPOSITORIES_SERVER_SIDE=true 여부로 두 경로가 갈립니다",
)

# 1. 배경 트랙 띠와 구분선 (sw=1.0 으로 범례 구분선 0.8 과 분리)
d.o.append(f'<rect x="16" y="{Y_T0}" width="{W - 32}" height="{H_T0}" fill="#F5F5F305"/>')
d.line(16, Y_T0, W - 16, Y_T0, RULE, 1.0)
d.line(16, Y_T1, W - 16, Y_T1, RULE, 1.0)
d.line(16, Y_BOT, W - 16, Y_BOT, RULE, 1.0)
d.line(LABEL_X1, Y_T0, LABEL_X1, Y_BOT, RULE, 1.0)

# 2. 열 헤더
for i, (_, _, label) in enumerate(COLS):
    _, _, cx = col_box(i)
    d.t(cx, HDR_Y, label, 11, MUTED, MONO, "middle", 600)

# 3. 좌측 트랙 라벨
d.t(LABEL_CX, Y_T0 + 48, "기존: 일반 tar", 13, WARN, KR, "middle", 600)
d.t(LABEL_CX, Y_T0 + 70, "호스트 경유", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_T0 + 88, "INCREMENTAL", 10.5, MUTED, MONO, "middle")

d.t(LABEL_CX, Y_T1 + 76, "개선: 서버 사이드", 13, OK, KR, "middle", 600)
d.t(LABEL_CX, Y_T1 + 98, "Gitaly 직송", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_T1 + 116, "SERVER_SIDE", 10.5, MUTED, MONO, "middle")

# 노드 y 좌표 (모두 4의 배수)
y_a = Y_T0 + 32  # 156
mid_a = y_a + BOX_H // 2  # 190

y_b = Y_T1 + 24  # 280
mid_b = y_b + BOX_H // 2  # 314
y_risk = Y_T1 + 128  # 384 (h=52 -> bottom 436, inside Y_BOT=460)

x0, w0, cx0 = col_box(0)
x1, w1, cx1 = col_box(1)
x2, w2, cx2 = col_box(2)
x3, w3, cx3 = col_box(3)

# 4. 화살표 (노드보다 먼저 그려 z-order 유지, 전부 직각)
# Track A (A1 -> A2 -> A3)
d.arrow([(x0 + w0, mid_a), (x1, mid_a)], WARN, "warn", 1.5)
d.t((x0 + w0 + x1) // 2, mid_a - 12, "A1", 12, WARN, MONO, "middle", 600)

d.arrow([(x1 + w1, mid_a), (x2, mid_a)], WARN, "warn", 1.5)
d.t((x1 + w1 + x2) // 2, mid_a - 12, "A2", 12, WARN, MONO, "middle", 600)

d.arrow([(x2 + w2, mid_a), (x3, mid_a)], WARN, "warn", 1.5)
d.t((x2 + w2 + x3) // 2, mid_a - 12, "A3", 12, WARN, MONO, "middle", 600)

# Track B (B1 -> B2 focal -> B3)
d.arrow([(x0 + w0, mid_b), (x1, mid_b)], OK, "ok", 1.5)
d.t((x0 + w0 + x1) // 2, mid_b - 12, "B1", 12, OK, MONO, "middle", 600)

d.arrow([(x1 + w1, mid_b), (x2, mid_b)], ACC, "acc", 1.8)
d.t((x1 + w1 + x2) // 2, mid_b - 12, "B2", 12, ACC, MONO, "middle", 700)

d.arrow([(x2 + w2, mid_b), (x3, mid_b)], OK, "ok", 1.5)
d.t((x2 + w2 + x3) // 2, mid_b - 12, "B3", 12, OK, MONO, "middle", 600)

# Track B Col 3 하단 위험 분기 (중간 삭제 시 복원 불가)
d.arrow([(cx3, y_b + BOX_H), (cx3, y_risk)], BAD, "bad", 1.4, dash="4 3")
d.t(cx3 - 10, (y_b + BOX_H + y_risk) // 2 + 4, "중간 삭제 시", 13, BAD, KR, "end", 600)

# 5. 노드 배치
# Track A (이전 tar 먼저 해제 -> 변경분 RPC 수집·병합 -> 새 자립형 tar)
draw_node(d, 0, y_a, "백업 호스트", "INCREMENTAL=yes", INFO, sub_kr=False)
draw_node(d, 1, y_a, "호스트 디스크", "이전 tar 먼저 해제", WARN)
draw_node(d, 2, y_a, "Gitaly → 호스트", "변경분 RPC 수집·병합", WARN)
draw_node(d, 3, y_a, "단일 자립형 tar", "전체+증분 통합 보관", WARN)

# Track B (BackupRepository RPC -> Gitaly 증분 번들 -> 객체 저장소 직송 -> 개별 사슬)
draw_node(
    d,
    0,
    y_b,
    "백업 호스트",
    "INCREMENTAL=yes",
    INFO,
    sub_kr=False,
    sub2="REPOSITORIES_SERVER_SIDE=true",
    sub2_kr=False,
)
draw_node(d, 1, y_b, "Gitaly 노드", "로컬 증분 번들 생성", OK)
draw_node(d, 2, y_b, "객체 저장소", "go_cloud_url 직송", ACC, focal=True)
draw_node(d, 3, y_b, "개별 증분 객체 사슬", "전체·증분·매니페스트", OK)

# Track B 위험 경고 박스
draw_node(d, 3, y_risk, "복원 사슬 단절", "수명 주기 삭제 주의", BAD, h=52)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("공통 실행", INFO),
        ("일반 tar (호스트 경유)", WARN),
        ("서버 사이드 (직송)", OK),
        ("객체 저장소 직송 (핵심)", ACC),
        ("사슬 단절 위험", BAD),
    ],
)

out_path = ASSETS / "04-02.incremental-vs-serverside.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
