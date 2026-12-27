# 타입 스펙: type-dp-security-matrix — SELinux 기본 정책(Type Enforcement)의 프로세스 도메인(httpd_t · mysqld_t) × 파일 타입(httpd_sys_content_t · mysqld_db_t · shadow_t) 허용/차단 격자. DAC 통과 뒤에도 도메인-타입 짝 불일치 시 차단된다. focal 은 httpd_t 가 shadow_t 에 접근할 때 DAC 통과 뒤에도 차단되는 대표 사례.
# 사실 출처: 노트 §3 > SELinux 도메인·타입 라벨 판정(httpd_t·mysqld_t 도메인, httpd_sys_content_t·mysqld_db_t·shadow_t 파일 타입, 기본 정책 Type Enforcement 는 Linux UID 가 아니라 도메인-타입 라벨 짝으로 판정, DAC 통과 뒤에도 짝 불일치 시 거부)
# Layout conventions: 스펙 §2 공식 준수. left_pad=36 · comp_col_w=280 · comp_role_gap=16 · role_col_w=280 · role_col_gap=16 · right_pad=36 → W=944. header_y=100 h=56, row_y0=172 row_h=68 row_stride=80(3행 rows_bottom=400), legend_y=428, H=472. 커넥터 없음. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, ACC, OK, BAD, KR, MONO

LP, CW, GAP, RW, RG, RP = 36, 280, 16, 280, 16, 36
N_ROLES, N_COMPS = 2, 3
W = LP + CW + GAP + N_ROLES * RW + (N_ROLES - 1) * RG + RP   # 944
HEAD_Y, HEAD_H = 100, 56
ROW_Y0, ROW_H, ROW_STRIDE = 172, 68, 80
ROWS_BOTTOM = ROW_Y0 + (N_COMPS - 1) * ROW_STRIDE + ROW_H     # 400
LEGEND_Y = ROWS_BOTTOM + 28                                   # 428
H = LEGEND_Y + 44                                             # 472


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


def rx(j):
    return LP + CW + GAP + j * (RW + RG)


def ry(k):
    return ROW_Y0 + k * ROW_STRIDE


d = D(W, H, "SECURITY MATRIX · 08-01 §3",
      "SELinux 는 프로세스 도메인과 파일 타입 라벨 짝으로 판정합니다",
      "프로세스 도메인 httpd_t 와 mysqld_t 두 열, 파일 타입 httpd_sys_content_t, mysqld_db_t, shadow_t 세 행의 접근 판정 격자. "
      "httpd_t 는 httpd_sys_content_t 만 허용되고 mysqld_db_t 와 shadow_t 는 차단된다. "
      "mysqld_t 는 mysqld_db_t 만 허용되고 httpd_sys_content_t 와 shadow_t 는 차단된다. "
      "DAC 통과 뒤에도 도메인-타입 짝이 맞지 않으면 차단되며 기본 정책은 Linux UID 대신 라벨로 판정한다.",
      lead="DAC 통과 뒤에도 도메인-타입 짝 불일치 시 차단 — 기본 정책(Type Enforcement)은 Linux UID 대신 라벨로 판정합니다.")

# 헤더 행
d.box(LP, HEAD_Y, CW, HEAD_H, "#161B22")
d.t(LP + CW / 2, HEAD_Y + 24, "파일 타입 (대상)", 13, INK, KR, "middle", 600)
d.t(LP + CW / 2, HEAD_Y + 44, "도메인 × 파일 라벨", 13, MUTED, KR, "middle")

ROLES = [
    ("httpd_t", "웹 서버 프로세스 도메인"),
    ("mysqld_t", "DB 서버 프로세스 도메인"),
]
for j, (code, name) in enumerate(ROLES):
    fit(code, 14, RW - 16)
    fit(name, 13, RW - 16)
    d.box(rx(j), HEAD_Y, RW, HEAD_H, "#161B22")
    d.t(rx(j) + RW / 2, HEAD_Y + 24, code, 14, INK, MONO, "middle", 600)
    d.t(rx(j) + RW / 2, HEAD_Y + 44, name, 13, MUTED, KR, "middle")

# 행 라벨
COMPS = [
    ("httpd_sys_content_t", "웹 콘텐츠 (/var/www/html)"),
    ("mysqld_db_t", "DB 데이터 파일"),
    ("shadow_t", "비밀번호 (/etc/shadow)"),
]
for k, (code, hint) in enumerate(COMPS):
    y = ry(k)
    fit(code, 13, CW - 28)
    fit(hint, 13, CW - 28)
    d.box(LP, y, CW, ROW_H)
    d.t(LP + 16, y + 28, code, 13, INK, MONO, "start", 600)
    d.t(LP + 16, y + 50, hint, 13, MUTED, kr(hint), "start")


def cell(k, j, value, sub, col, focal=False):
    x, y = rx(j), ry(k)
    fit(value, 13, RW - 16)
    fit(sub, 13, RW - 16)
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{RW}" height="{ROW_H}" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
        tc = ACC
    else:
        d.tone(x, y, RW, ROW_H, col, 6, "14", 1.1)
        tc = col
    d.t(x + RW / 2, y + 28, value, 13, tc, kr(value), "middle", 600)
    d.t(x + RW / 2, y + 50, sub, 13, MUTED, kr(sub), "middle")


# Row 0: httpd_sys_content_t
cell(0, 0, "허용 (Allow)", "웹 도메인 · 웹 파일 일치", OK)
cell(0, 1, "차단 (Deny)", "도메인 · 타입 불일치", BAD)
# Row 1: mysqld_db_t
cell(1, 0, "차단 (Deny)", "도메인 · 타입 불일치", BAD)
cell(1, 1, "허용 (Allow)", "DB 도메인 · DB 파일 일치", OK)
# Row 2: shadow_t (focal: httpd_t × shadow_t)
cell(2, 0, "차단 (Deny)", "DAC 통과 뒤에도 차단", ACC, focal=True)
cell(2, 1, "차단 (Deny)", "민감 파일 접근 불가", BAD)

d.legend(LEGEND_Y, [
    ("도메인-타입 일치 허용", OK),
    ("짝 불일치 차단", BAD),
    ("대표 차단 (DAC 통과 후 거부)", ACC),
])
d.save(str(ASSETS / "08-01.selinux-label-matrix.svg"))
print("ok 08-01 selinux-label-matrix")
