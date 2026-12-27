# 타입 스펙: type-dp-security-matrix — 민감 호스트 경로 6종(/, /var/run/docker.sock, /etc, /var/log, /proc, /sys) × 4축(노출 범위·탈출 위험·:ro 붙여도 남는 위험·방어/대체) 보안 매트릭스. focal 은 /var/run/docker.sock × 노출 범위(호스트 root 등가).
# 사실 출처: 노트 §4(/ 루트 전체 및 :ro 시 내부 소켓 접속 잔존 · /var/run/docker.sock root 등가 및 :ro 무효 · /etc passwd/cron/init · /var/log kubelet symlink 탈출 · /proc 커널 파라미터 · /sys cgroup/장치 제어 · BuildKit·Buildah·PSA 차단)
# Layout conventions: §2 결정론적 공식(left_pad=12, comp_col_w=208, comp_role_gap=12, role_col_w=148, role_col_gap=16, right_pad=48 → W=920), 커넥터 없음, focal 1곳.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

# §2 결정론적 좌표 공식
LEFT_PAD = 12
RIGHT_PAD = 48
COMP_COL_W = 208
COMP_ROLE_GAP = 12
ROLE_COL_W = 148
ROLE_COL_GAP = 16
HEADER_H = 52
ROW_H = 44
ROW_STRIDE = 48

ROLES = [
    ("노출 범위",   "호스트 자산"),
    ("탈출 · 변조", "공격 경로"),
    (":ro 붙여도", "남는 위험"),
    ("방어 · 대체", "권장 통제"),
]

PATHS = [
    ("/",                    "루트 전체"),
    ("/var/run/docker.sock", "소켓"),
    ("/etc",                 "설정·계정"),
    ("/var/log",             "K8s 로그"),
    ("/proc",                "프로세스"),
    ("/sys",                 "cgroup·장치"),
]

# grid[row][col] = (value, state, focal_sub)
# state: "focal" | "bad" | "warn" | "ok"
GRID = [
    [("파일시스템 전체", "bad", None),   ("즉시 호스트 장악", "bad", None),   ("시크릿·소켓 접속", "bad", None),  ("PSA 차단", "ok", None)],
    [("호스트 root 등가", "focal", "데몬 명령 실행"), ("root 컨테이너 생성", "bad", None), ("소켓 API 허용", "bad", None), ("BuildKit·Buildah", "ok", None)],
    [("passwd · cron", "bad", None),   ("계정·init 변조", "bad", None),    ("설정 파일 노출", "warn", None),   ("ConfigMap 분리", "ok", None)],
    [("로그 symlink", "bad", None),    ("kubelet 링크 탈출", "bad", None), ("타 파드 로그 노출", "warn", None), ("전용 NS · :ro", "ok", None)],
    [("커널 · 프로세스", "bad", None),  ("설정·메모리 변조", "bad", None),  ("호스트 정보 노출", "warn", None), ("기본 마스킹", "ok", None)],
    [("cgroup · 장치", "bad", None),   ("커널 제어 변조", "bad", None),    ("장치 정보 노출", "warn", None),   ("기본 ro 유지", "ok", None)],
]

N_ROLES = len(ROLES)
N_COMP = len(PATHS)
W = LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + N_ROLES * ROLE_COL_W + (N_ROLES - 1) * ROLE_COL_GAP + RIGHT_PAD  # 920
HEADER_Y = 92
ROW_Y0 = 156
ROWS_BOTTOM = ROW_Y0 + (N_COMP - 1) * ROW_STRIDE + ROW_H  # 440
LEGEND_Y = ROWS_BOTTOM + 24                               # 464
H = LEGEND_Y + 52                                         # 516


class D12(D):
    """공용 dd.py 수정 없이 lead(y=74)와 legend(y+22) 한글 크기를 12px로 상향."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_lab = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(44 + w_lab)


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


def role_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)


d = D12(
    W, H, "SECURITY MATRIX · 09-01 §4",
    "민감 마운트 경로별 노출 권한과 방어 매트릭스",
    "호스트 루트(/), /var/run/docker.sock, /etc, /var/log, /proc, /sys 6개 경로를 노출 범위, 탈출 위험, :ro 적용 뒤 남는 위험, "
    "방어 수단 네 축으로 대조한다. docker.sock과 이를 포함한 루트(/)는 :ro 마운트로도 소켓 API 호출이 막히지 않는다.",
    lead="경로마다 탈출 방식이 다르며, docker.sock과 루트(/)는 :ro를 붙여도 소켓 접속이 열려 있습니다.",
)

# Header row
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, sw=0.9, r=6)
d.t(LEFT_PAD + COMP_COL_W / 2, HEADER_Y + 22, "마운트 경로", 13, INK, KR, weight=600)
d.t(LEFT_PAD + COMP_COL_W / 2, HEADER_Y + 40, "호스트 경로", 12, MUTED, KR)

for j, (rname, rsub) in enumerate(ROLES):
    rx = role_x(j)
    d.box(rx, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, RULE, sw=1.0, r=6)
    fit(rname, 13, ROLE_COL_W - 12)
    fit(rsub, 12, ROLE_COL_W - 12)
    d.t(rx + ROLE_COL_W / 2, HEADER_Y + 22, rname, 13, INK, kr(rname), weight=600)
    d.t(rx + ROLE_COL_W / 2, HEADER_Y + 40, rsub, 12, MUTED, kr(rsub))

# Data rows
for i, (pname, hint) in enumerate(PATHS):
    ry = ROW_Y0 + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_COL_W, ROW_H, PAPER2, RULE, sw=0.9, r=4)
    p_w = sum(12 if "가" <= c <= "힣" else 12 * 0.62 for c in pname)
    h_w = sum(12 if "가" <= c <= "힣" else 12 * 0.62 for c in hint)
    assert p_w + h_w + 28 <= COMP_COL_W, (pname, hint, p_w, h_w)
    d.t(LEFT_PAD + 12, ry + 26, pname, 12, INK, MONO, anchor="start", weight=600)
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
    ("root 등가 (핵심)", ACC),
    ("직접 탈출·변조", BAD),
    ("정보 노출 잔존", WARN),
    ("권장 방어·대체", OK),
])

d.save(str(ASSETS / "09-01.sensitive-mounts.svg"))
print("ok 09-01 sensitive-mounts")
