# 타입 스펙: type-flowchart
# 23-01 baseline-namespace PSA 어드미션 판정 흐름 — 실제 값 갈림길
# 본문: baseline-namespace(enforce: baseline, warn: restricted, audit: restricted)에
#   Pod 생성 요청 3건이 들어올 때 privileged: true 는 403 거부, runAsNonRoot 미지정은
#   Warning+감사 로그 허용, 최소 권한 web-app 은 무경고 허용으로 갈린다.
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER2, KR, MONO
from ddx import fit

W, H = 960, 600

d = D(
    W,
    H,
    "KUBERNETES PATTERNS · 23-01",
    "PSA 어드미션 판정 흐름 — baseline-namespace",
    "enforce: baseline, warn: restricted, audit: restricted 네임스페이스에서 Pod 요청 3건이 403 거부, Warning·감사 허용, 무경고 허용으로 갈리는 판정 흐름",
    lead="enforce: baseline · warn: restricted · audit: restricted 조합에서 실제 Pod 요청 3건이 갈리는 경로입니다",
)

CY = 168
DW, DH = 164, 108
D1_X, D2_X = 212, 488
OUT_Y, OUT_H = 276, 76

def diamond(x, cy, line1, line2, c, focal=False):
    cx = x + DW // 2
    pts = f"{cx},{cy - DH // 2} {x + DW},{cy} {cx},{cy + DH // 2} {x},{cy}"
    if focal:
        d.o.append(f'<polygon points="{pts}" fill="{ACC}14" stroke="{ACC}" stroke-width="1.5"/>')
        tc = ACC
    else:
        d.o.append(f'<polygon points="{pts}" fill="{c}14" stroke="{c}" stroke-width="1.2"/>')
        tc = c
    d.t(cx, cy - 6, line1, 12, tc, MONO, "middle", 600)
    d.t(cx, cy + 14, line2, 13, tc, KR, "middle", 600)

# 시작 타원 (Oval)
d.o.append(
    f'<rect x="24" y="{CY - 30}" width="144" height="60" rx="30" '
    f'fill="{INFO}12" stroke="{INFO}" stroke-width="1.2"/>'
)
d.t(96, CY - 4, "시작: Pod 생성", 13, INFO, KR, "middle", 600)
d.t(96, CY + 16, "baseline-namespace", 11, MUTED, MONO, "middle")

# 시작 → 마름모 1
d.arrow([(168, CY), (D1_X - 4, CY)], INFO, "info", 1.5)
d.t(188, CY - 12, "1", 12, INFO, MONO, "middle", 600)

# 마름모 1 (FOCAL — enforce: baseline)
diamond(D1_X, CY, "baseline", "위반인가?", ACC, focal=True)

# 마름모 1 아래(예) → 403 거부
D1_CX = D1_X + DW // 2
d.arrow([(D1_CX, CY + DH // 2), (D1_CX, OUT_Y - 4)], BAD, "bad", 1.5)
d.t(D1_CX + 12, CY + DH // 2 + 30, "2a 예", 13, BAD, KR, "start", 600)

O1_W = 260
d.tone(D1_CX - O1_W // 2, OUT_Y, O1_W, OUT_H, BAD, 6, "12", 1.4)
d.t(D1_CX, OUT_Y + 26, "403 Forbidden 거부", 13, BAD, KR, "middle", 600)
d.t(D1_CX, OUT_Y + 46, "enforce: baseline 차단", 13, INK, KR, "middle")
d.t(D1_CX, OUT_Y + 64, fit("중복 경고 생략 · 감사 어노테이션 기록", 12.5, O1_W - 16, "o1-note"), 12.5, MUTED, KR, "middle")

# 마름모 1 오른쪽(아니오) → 마름모 2
d.arrow([(D1_X + DW, CY), (D2_X - 4, CY)], INFO, "info", 1.5)
d.t((D1_X + DW + D2_X) // 2, CY - 12, "2b 아니오", 13, INFO, KR, "middle", 600)

# 마름모 2 (warn·audit: restricted)
diamond(D2_X, CY, "restricted", "위반인가?", INFO, focal=False)

# 마름모 2 아래(예) → 허용 + Warning + Audit
D2_CX = D2_X + DW // 2
d.arrow([(D2_CX, CY + DH // 2), (D2_CX, OUT_Y - 4)], WARN, "warn", 1.5)
d.t(D2_CX + 12, CY + DH // 2 + 30, "3a 예", 13, WARN, KR, "start", 600)

O2_W = 256
d.tone(D2_CX - O2_W // 2, OUT_Y, O2_W, OUT_H, WARN, 6, "12", 1.4)
d.t(D2_CX, OUT_Y + 26, "허용 + Warning · Audit", 13, WARN, KR, "middle", 600)
d.t(D2_CX, OUT_Y + 46, "warn · audit: restricted", 11.5, INK, MONO, "middle")
d.t(D2_CX, OUT_Y + 64, fit("etcd 저장 · 경고 · 감사 기록", 12.5, O2_W - 16, "o2-note"), 12.5, MUTED, KR, "middle")

# 마름모 2 오른쪽(아니오) → 무경고 허용
O3_X, O3_W = 740, 196
d.arrow([(D2_X + DW, CY), (O3_X - 4, CY)], OK, "ok", 1.5)
d.t((D2_X + DW + O3_X) // 2, CY - 12, "3b 아니오", 13, OK, KR, "middle", 600)

d.tone(O3_X, CY - 38, O3_W, 76, OK, 6, "12", 1.4)
d.t(O3_X + O3_W // 2, CY - 12, "무경고 허용", 14, OK, KR, "middle", 600)
d.t(O3_X + O3_W // 2, CY + 10, "baseline·restricted 충족", 13, INK, KR, "middle")
d.t(O3_X + O3_W // 2, CY + 28, "etcd 저장 · 정상 스케줄", 13, MUTED, KR, "middle")

# ── 하단 실제 Pod 요청 3건 카드 ─────────────────────────────────────────────
PY = 396
d.t(24, PY - 12, "실제 Pod 생성 요청 3건 판정", 13, SOFT, KR, "start", 600)

CARDS = [
    (
        "요청 1 · 특권 컨테이너",
        [("privileged: true", MONO, 12)],
        "경로: 1 → 2a (enforce 차단)",
        "결과: 403 Forbidden",
        BAD,
    ),
    (
        "요청 2 · 비루트 미지정",
        [("privileged: false", MONO, 12), ("runAsNonRoot 미지정", KR, 12.5)],
        "경로: 1 → 2b → 3a (warn · audit)",
        "결과: 허용 + Warning + 감사",
        WARN,
    ),
    (
        "요청 3 · 최소 권한 web-app",
        [
            ("runAsNonRoot: true · drop: ALL", MONO, 11.5),
            ("seccomp: RuntimeDefault", MONO, 11.5),
            ("allowPrivilegeEscalation: false", MONO, 11.5),
        ],
        "경로: 1 → 2b → 3b (전 기준 충족)",
        "결과: 무경고 허용",
        OK,
    ),
]

CW, CG, CH = 292, 18, 132
for i, (head, vals, path_txt, res, c) in enumerate(CARDS):
    x = 24 + i * (CW + CG)
    d.box(x, PY, CW, CH, PAPER2, c, 1.1, 6)
    d.t(x + 14, PY + 23, fit(head, 13, CW - 28, head), 13, c, KR, "start", 600)
    if len(vals) == 1:
        txt, fnt, sz = vals[0]
        d.t(x + 14, PY + 58, fit(txt, sz, CW - 28, txt), sz, INK, fnt, "start")
    elif len(vals) == 2:
        for k, (txt, fnt, sz) in enumerate(vals):
            d.t(x + 14, PY + 48 + k * 20, fit(txt, sz, CW - 28, txt), sz, INK, fnt, "start")
    else:
        for k, (txt, fnt, sz) in enumerate(vals):
            d.t(x + 14, PY + 43 + k * 17, fit(txt, sz, CW - 28, txt), sz, INK, fnt, "start")
    d.t(x + 14, PY + 96, fit(path_txt, 13, CW - 28, path_txt), 13, MUTED, KR, "start")
    d.t(x + 14, PY + 116, fit(res, 13, CW - 28, res), 13, c, KR, "start", 600)

# ── 범례 (여유 24px 확보: 600 - (552 + 24) = 24 >= 16) ─────────────────────
LEG_Y = 552
d.legend(
    LEG_Y,
    [
        ("enforce 판정", ACC),
        ("warn·audit 판정", INFO),
        ("403 거부", BAD),
        ("경고·감사 허용", WARN),
        ("무경고 허용", OK),
    ],
)

d.save("23-01.psa-admission-flow.svg")
print("ok gen-23-01.psa-admission-flow")
