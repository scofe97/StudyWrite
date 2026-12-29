# 01-03 §4 대표 데몬·도구 5종의 확장자 필터와 백업 잔류 사고 비교 행렬.
# 타입 스펙: type-dp-security-matrix — 도구 5종 × [인식 파일 패턴 · 조용한 무시 함정 · 백업 잔류 사고] 격자 행렬.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, BAD, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

# Parametric formulas (§2 type-dp-security-matrix, multiples of 4)
LEFT_PAD = 12
RIGHT_PAD = 24
COMP_W = 216
COMP_GAP = 12
ROLE_W = 216
ROLE_GAP = 16
N_ROLES = 3
N_COMPS = 5

W = LEFT_PAD + COMP_W + COMP_GAP + N_ROLES * ROLE_W + (N_ROLES - 1) * ROLE_GAP + RIGHT_PAD  # 944
HDR_Y, HDR_H = 92, 52
ROW_Y0, ROW_H, ROW_STRIDE = 156, 52, 60
ROWS_BOT = ROW_Y0 + (N_COMPS - 1) * ROW_STRIDE + ROW_H                                       # 448
LEG_Y = ROWS_BOT + 20                                                                        # 468
H = LEG_Y + 44                                                                               # 512

def role_x(j): return LEFT_PAD + COMP_W + COMP_GAP + j * (ROLE_W + ROLE_GAP)                 # 240, 472, 704
def role_cx(j): return role_x(j) + ROLE_W // 2                                               # 348, 580, 812
def row_y(k): return ROW_Y0 + k * ROW_STRIDE                                                 # 156, 216, 276, 336, 396

d = D(W, H, "PARSER FILTER · BACKUP HAZARD MATRIX",
      "도구별 드롭인 파일 필터와 백업 잔류 사고",
      "systemd·sysctl.d, exports.d, sudoers.d, sshd_config.d, kubelet staticPodPath 5종의 파일명 인식 규칙과 조용한 무시·백업 잔류 사고를 비교한 격자 행렬.",
      "파서마다 확장자와 점(.) 처리 규칙이 달라 같은 백업 습관도 어떤 도구에서는 무시되고 어떤 도구에서는 중복 실행을 부릅니다")

# Header row (no connectors — pure matrix per type-dp-security-matrix §3)
d.box(LEFT_PAD, HDR_Y, COMP_W, HDR_H, PAPER2, RULE, 0.9, 6)
d.t(LEFT_PAD + COMP_W // 2, HDR_Y + 23, "도구 · 디렉터리", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_W // 2, HDR_Y + 42, "비교 대상 5종", 13, MUTED, KR, "middle")

roles = [
    ("인식 파일 패턴", "MATCH RULE"),
    ("조용한 무시 함정", "SILENT SKIP"),
    ("백업 잔류 사고", "BACKUP RISK"),
]
for j, (name, code) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, HDR_Y, ROLE_W, HDR_H, "#1D2430", RULE, 1.0, 6)
    d.t(role_cx(j), HDR_Y + 23, name, 13, INK, KR, "middle", 600)
    d.t(role_cx(j), HDR_Y + 42, code, 11, MUTED, MONO, "middle")

# Rows: all Korean labels 13px (13/944 = 1.38% >= 1.3%)
rows = [
    ("systemd · sysctl.d", "*.d/", [
        ("*.conf 만 인식", INFO, False, None),
        (".bak · .orig 무시", OK, False, None),
        ("old-99.conf 잔존 적용", WARN, False, None),
    ]),
    ("exports.d", "NFS", [
        ("*.exports 만 인식", INFO, False, None),
        ("k8s.conf 조용히 무시", WARN, False, None),
        (".exports 끝 파일 적재", WARN, False, None),
    ]),
    ("sudoers.d", "권한", [
        ("점(.) · ~ 제외 전체", WARN, False, None),
        ("10-ops.conf 통째 무시", WARN, False, None),
        ("10_ops_bak 권한 잔존", BAD, False, None),
    ]),
    ("sshd_config.d", "SSH", [
        ("Include *.conf 글롭", INFO, False, None),
        ("하단 Include 시 무시", WARN, False, None),
        ("앞순서 .conf 우선 승", WARN, False, None),
    ]),
    ("staticPodPath", "kubelet", [
        ("비숨김 전체 파싱", BAD, False, None),
        ("선두 점(.)만 제외", INFO, False, None),
        ("etcd.yaml.bak 중복 파싱", ACC, True, "확장자 필터 없음 · 외부 격리"),
    ]),
]

for k, (comp, hint, cells) in enumerate(rows):
    ry = row_y(k)
    d.box(LEFT_PAD, ry, COMP_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LEFT_PAD + 12, ry + 31, comp, 12, INK, MONO, "start", 600)
    is_kr = any('가' <= ch <= '힣' for ch in hint)
    d.t(LEFT_PAD + COMP_W - 12, ry + 31, hint, 13 if is_kr else 12, MUTED, KR if is_kr else MONO, "end")

    for j, (val, col, focal, sub) in enumerate(cells):
        rx = role_x(j)
        cx = role_cx(j)
        if focal:
            d.tone(rx, ry, ROLE_W, ROW_H, ACC, r=4, op="18", sw=1.5)
            d.t(cx, ry + 22, val, 13, ACC, KR, "middle", 600)
            d.t(cx, ry + 42, sub, 13, MUTED, KR, "middle")
        else:
            d.tone(rx, ry, ROLE_W, ROW_H, col, r=4, op="12", sw=0.9)
            d.t(cx, ry + 31, val, 13, INK if col == INFO else col, KR, "middle", 600 if col in (BAD, OK) else 400)

d.legend(LEG_Y, [
    ("확장자 무관 위험 (핵심)", ACC),
    ("패턴 기준", INFO),
    ("백업 무시 안전", OK),
    ("조용한 무시 · 조건 주의", WARN),
    ("백업 즉시 사고", BAD),
])
d.save("01-03.filter-semantics-matrix.svg")
