# 타입 스펙: type-process
# 01-02 rootless 빌드의 조건 — 전체 지도
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 356


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)을 맞추는 로컬 보조 클래스."""

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 48 + sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)

    def pill(s, cx, cy, txt, c, pad=12):
        w = sum(13 if "가" <= ch <= "힣" else 8 for ch in txt) + pad * 2
        s.o.append(
            f'<rect x="{cx - w / 2:.1f}" y="{cy - 12}" width="{w:.1f}" height="24" '
            f'rx="12" fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>'
        )
        s.t(cx, cy + 5, txt, 13, c, KR)


d = D13(
    W, H,
    "DEVOPS · CONTAINER · 01-02",
    "rootless 빌드의 조건 전체 지도",
    "RUN 격리 문제에서 출발해 rootless 네 조건, 실행 모델 비교, PSS 인프라 분리까지 이어지는 4단계 지도",
    lead=None,
)
d.t(12, 74, "RUN 격리 문제(§1) → 네 조건(§2) → 실행 모델 비교(§3) → PSS 분리(§4)", 13, MUTED, KR, "start")

Y0 = 104
BOX_H = 164
ARROW_Y = Y0 + BOX_H // 2

# 1. 문제 (§1)
X1, W1 = 24, 200
d.tone(X1, Y0, W1, BOX_H, BAD, 6, "10", 1.2)
d.t(X1 + W1 // 2, Y0 + 28, "1. RUN 권한 문제", 14, BAD, KR, "middle", 600)
d.t(X1 + W1 // 2, Y0 + 58, "RUN 마다 임시 컨테이너", 13, INK, KR, "middle")
d.t(X1 + W1 // 2, Y0 + 82, "unshare · mount 차단", 13, MUTED, KR, "middle")
d.t(X1 + W1 // 2, Y0 + 106, "CAP_SYS_ADMIN 부재", 13, MUTED, KR, "middle")
d.pill(X1 + W1 // 2, Y0 + 140, "EPERM 거부", BAD)

# 화살표 1 -> 2
X2, W2 = 248, 216
d.arrow([(X1 + W1 + 2, ARROW_Y), (X2 - 2, ARROW_Y)], MUTED, "ar", 1.3)

# 2. 조건 (§2) — FOCAL
d.tone(X2, Y0, W2, BOX_H, ACC, 6, "14", 1.4)
d.t(X2 + W2 // 2, Y0 + 28, "2. rootless 네 조건", 14, ACC, KR, "middle", 600)
d.t(X2 + W2 // 2, Y0 + 58, "노드 userns · ID 위임", 13, INK, KR, "middle")
d.t(X2 + W2 // 2, Y0 + 82, "OverlayFS·대체 스냅숏터", 13, INK, KR, "middle")
d.t(X2 + W2 // 2, Y0 + 106, "seccomp·AppArmor·/proc", 13, MUTED, KR, "middle")
d.pill(X2 + W2 // 2, Y0 + 140, "비특권 빌드 성립", ACC)

# 화살표 2 -> 3
X3, W3 = 488, 228
d.arrow([(X2 + W2 + 2, ARROW_Y), (X3 - 2, ARROW_Y)], MUTED, "ar", 1.3)

# 3. 비교 (§3)
d.tone(X3, Y0, W3, BOX_H, INFO, 6, "10", 1.2)
d.t(X3 + W3 // 2, Y0 + 28, "3. RUN 실행 모델", 14, INFO, KR, "middle", 600)
d.t(X3 + W3 // 2, Y0 + 58, "BuildKit: runc 격리", 13, INK, KR, "middle")
d.t(X3 + W3 // 2, Y0 + 82, "Kaniko: 스냅숏·완화 불필요", 13, MUTED, KR, "middle")
d.t(X3 + W3 // 2, Y0 + 106, "실행 형태 3종 비교", 13, MUTED, KR, "middle")
d.pill(X3 + W3 // 2, Y0 + 140, "격리 주체 선택", INFO)

# 화살표 3 -> 4
X4, W4 = 740, 196
d.arrow([(X3 + W3 + 2, ARROW_Y), (X4 - 2, ARROW_Y)], MUTED, "ar", 1.3)

# 4. 한계와 분리 (§4)
d.tone(X4, Y0, W4, BOX_H, WARN, 6, "10", 1.2)
d.t(X4 + W4 // 2, Y0 + 28, "4. PSS 제약·분리", 14, WARN, KR, "middle", 600)
d.t(X4 + W4 // 2, Y0 + 58, "PSS baseline 충돌", 13, INK, KR, "middle")
d.t(X4 + W4 // 2, Y0 + 82, "전용 네임스페이스", 13, MUTED, KR, "middle")
d.t(X4 + W4 // 2, Y0 + 106, "Taints·nodeAffinity", 13, MUTED, KR, "middle")
d.pill(X4 + W4 // 2, Y0 + 140, "인프라 분리 설계", WARN)

# 범례
LEG_Y = Y0 + BOX_H + 36
d.legend(LEG_Y, [
    ("문제 상황", BAD),
    ("네 조건", ACC),
    ("실행 모델 비교", INFO),
    ("PSS 제약·분리", WARN),
])

d.save("01-02.chapter-overview.svg")
print("ok gen-01-02.chapter-overview")
