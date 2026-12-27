# 타입 스펙: type-dp-security-matrix — 시크릿 4성질(1 기밀성 3구간: 1a 저장·1b 이동·1c 사용, 2 폐기·순환, 3 독립 생애주기, 4 최소 노출) × 4축(목표 상태·위반 시 위험·남는 한계·핵심 통제) 보안 매트릭스. 커넥터 없음. focal 은 1a 저장 기밀성 × 남는 한계(복호화 키 회귀).
# 사실 출처: 노트 §1(4성질: 구간별 기밀성(저장·이동 암호문, 사용 메모리 noswap 전제), 폐기·순환, 독립 생애주기, 최소 노출·쓰기 전용, 복호화 키 전달 회귀)
# Layout conventions: §2 결정론적 좌표 공식(left_pad=16, comp_col_w=204, comp_role_gap=12, role_col_w=148, role_col_gap=16, right_pad=48 → W=920), 커넥터 없음, 1a~1c 기밀성 묶음선 x=12, focal 1곳.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

LEFT_PAD = 16
RIGHT_PAD = 48
COMP_COL_W = 204
COMP_ROLE_GAP = 12
ROLE_COL_W = 148
ROLE_COL_GAP = 16
HEADER_H = 52
ROW_H = 44
ROW_STRIDE = 48

ROLES = [
    ("목표 상태", "권장 형태"),
    ("위반 시 위험", "노출·유출"),
    ("남는 한계", "키·운영 제약"),
    ("핵심 통제", "설계 기준"),
]

PROPS = [
    ("1a 저장 기밀성", "저장소"),
    ("1b 이동 기밀성", "네트워크"),
    ("1c 사용 기밀성", "런타임"),
    ("2 폐기 · 순환", "수명"),
    ("3 독립 생애주기", "배포"),
    ("4 최소 노출", "권한"),
]

GRID = [
    [("암호문 보관", "ok", None),       ("저장소 전원 열람", "bad", None),  ("복호화 키 회귀", "focal", "키도 시크릿"), ("KMS v2 · 키 분리", "ok", None)],
    [("TLS 암호화 전송", "ok", None),   ("스니핑 · 도청", "bad", None),    ("X.509 개인키 필요", "warn", None),         ("mTLS · 메시 위임", "ok", None)],
    [("메모리 유지(noswap)", "ok", None), ("디스크·스왑 잔존", "bad", None), ("root · 스왑 열람", "bad", None),           ("noswap · 비root", "ok", None)],
    [("즉시 무효·교체", "ok", None),     ("탈취 키 장기 악용", "bad", None), ("env 생성 시 고정", "warn", None),          ("파일 마운트·재읽기", "ok", None)],
    [("앱·시크릿 분리", "ok", None),     ("이미지 재빌드 강제", "bad", None), ("앱 재로딩 구현", "warn", None),           ("외부 저장소·Secret", "ok", None)],
    [("필요 파드·쓰기전용", "ok", None),  ("소스·관리자 열람", "bad", None), ("공용 설정 혼재", "warn", None),            ("RBAC · 설정 분리", "ok", None)],
]

N_ROLES = len(ROLES)
N_COMP = len(PROPS)
W = LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + N_ROLES * ROLE_COL_W + (N_ROLES - 1) * ROLE_COL_GAP + RIGHT_PAD  # 920
HEADER_Y = 92
ROW_Y0 = 156
ROWS_BOTTOM = ROW_Y0 + (N_COMP - 1) * ROW_STRIDE + ROW_H  # 440
LEGEND_Y = ROWS_BOTTOM + 24                               # 464
H = LEGEND_Y + 56                                         # 520


class D12(D):
    """공용 dd.py 수정 없이 lead와 legend 한글 크기를 12px(폭 920의 1.3%)로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 40 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))
        assert x <= s.w - 16, f"legend overflow: {x}"


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


def role_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)


d = D12(
    W, H, "SECURITY MATRIX · 12-01 §1",
    "시크릿 4성질과 구간별 위험·통제 매트릭스",
    "시크릿의 네 성질(1 구간별 기밀성: 1a 저장·1b 이동·1c 사용(noswap 전제), 2 폐기·순환, 3 독립 생애주기, 4 최소 노출)을 목표 상태, 위반 시 위험, 남는 한계, 핵심 통제 네 축으로 대조한다. "
    "저장 중 암호화에도 복호화 키 자체가 또 하나의 시크릿이라는 회귀 한계가 남는다.",
    lead="1 기밀성(저장·이동·사용 3구간)과 2~4 수명·노출 네 성질입니다. 암호화는 문제를 복호화 키 전달로 한 칸 미룹니다.",
)

# Header row
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, sw=0.9, r=6)
d.t(LEFT_PAD + COMP_COL_W / 2, HEADER_Y + 22, "시크릿 4성질", 13, INK, KR, weight=600)
d.t(LEFT_PAD + COMP_COL_W / 2, HEADER_Y + 40, "1 기밀성(3구간)·2~4 원칙", 12, MUTED, KR)

# 1a~1c 기밀성 3구간 묶음선 (구조 중립색 MUTED)
d.line(12, ROW_Y0 + 4, 12, ROW_Y0 + 2 * ROW_STRIDE + ROW_H - 4, MUTED, 2.4)

for j, (rname, rsub) in enumerate(ROLES):
    rx = role_x(j)
    d.box(rx, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, RULE, sw=1.0, r=6)
    fit(rname, 13, ROLE_COL_W - 12)
    fit(rsub, 12, ROLE_COL_W - 12)
    d.t(rx + ROLE_COL_W / 2, HEADER_Y + 22, rname, 13, INK, kr(rname), weight=600)
    d.t(rx + ROLE_COL_W / 2, HEADER_Y + 40, rsub, 12, MUTED, kr(rsub))

# Data rows
for i, (pname, hint) in enumerate(PROPS):
    ry = ROW_Y0 + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_COL_W, ROW_H, PAPER2, RULE, sw=0.9, r=4)
    p_w = sum(13 if "가" <= c <= "힣" else 13 * 0.62 for c in pname)
    h_w = sum(12 if "가" <= c <= "힣" else 12 * 0.62 for c in hint)
    assert p_w + h_w + 28 <= COMP_COL_W, (pname, hint, p_w, h_w)
    d.t(LEFT_PAD + 12, ry + 26, pname, 13, INK, kr(pname), anchor="start", weight=600)
    d.t(LEFT_PAD + COMP_COL_W - 12, ry + 26, hint, 12, MUTED, kr(hint), anchor="end")

    for j, (val, st, sub) in enumerate(GRID[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + ROLE_COL_W / 2
        fam = kr(val)
        fit(val, 12, ROLE_COL_W - 12)
        if st == "focal":
            fit(sub, 12, ROLE_COL_W - 12)
            d.tone(cx_box, ry, ROLE_COL_W, ROW_H, ACC, r=4, op="1C", sw=1.5)
            d.t(cx_mid, ry + 18, val, 12, ACC, fam, weight=600)
            d.t(cx_mid, ry + 36, sub, 12, ACC, kr(sub))
        elif st == "bad":
            d.tone(cx_box, ry, ROLE_COL_W, ROW_H, BAD, r=4, op="14", sw=1.0)
            d.t(cx_mid, ry + 26, val, 12, BAD, fam, weight=600)
        elif st == "warn":
            d.tone(cx_box, ry, ROLE_COL_W, ROW_H, WARN, r=4, op="12", sw=0.9)
            d.t(cx_mid, ry + 26, val, 12, WARN, fam, weight=600)
        else:
            d.tone(cx_box, ry, ROLE_COL_W, ROW_H, OK, r=4, op="12", sw=0.9)
            d.t(cx_mid, ry + 26, val, 12, OK, fam, weight=600)

d.legend(LEGEND_Y, [
    ("키 회귀 (초점)", ACC),
    ("직접 유출·한계", BAD),
    ("운영 제약", WARN),
    ("목표 · 권장 통제", OK),
])
d.save(str(ASSETS / "12-01.secret-properties.svg"))
print("ok 12-01 secret-properties")
