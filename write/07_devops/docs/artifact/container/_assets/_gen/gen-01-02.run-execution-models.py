# 타입 스펙: type-flowchart
# 01-02 RUN 실행 모델 비교 — BuildKit 과 Kaniko
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 408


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


d = D13(
    W, H,
    "DEVOPS · CONTAINER · 01-02",
    "RUN 실행 모델 — BuildKit 과 Kaniko",
    "동일한 RUN 명령이 BuildKit(A1→A2)에서는 runc 컨테이너 격리로, Kaniko(B1→B2)에서는 유저스페이스 스냅숏으로 처리되는 흐름",
    lead=None,
)
d.t(12, 74, "시작: RUN 지시어 → BuildKit 격리 경로(A1→A2) vs Kaniko 스냅숏 경로(B1→B2)", 13, MUTED, KR, "start")

# 공통 입력 (좌측)
IN_X, IN_Y, IN_W, IN_H = 24, 168, 184, 88
d.tone(IN_X, IN_Y, IN_W, IN_H, INFO, 6, "12", 1.2)
d.t(IN_X + IN_W // 2, IN_Y + 26, "시작: RUN 지시어", 14, INFO, KR, "middle", 600)
d.t(IN_X + IN_W // 2, IN_Y + 52, "RUN apt-get install", 12, INK, MONO, "middle")
d.t(IN_X + IN_W // 2, IN_Y + 74, "셸 명령 실행 요청", 13, MUTED, KR, "middle")

# 분기 좌표 (4의 배수)
PATH_X, PATH_W = 256, 312
OUT_X, OUT_W = 640, 296
PATH_H = 104
TURN_X = 232

# ── 상단 분기: BuildKit (runc OCI 워커, FOCAL) ──────────────────
UP_Y = 96
UP_MID = UP_Y + PATH_H // 2

d.arrow([(IN_X + IN_W + 2, IN_Y + 28), (TURN_X, IN_Y + 28), (TURN_X, UP_MID), (PATH_X - 2, UP_MID)], ACC, "acc", 1.4)

d.tone(PATH_X, UP_Y, PATH_W, PATH_H, ACC, 6, "14", 1.4)
d.t(PATH_X + 16, UP_Y + 28, "A1. BuildKit: runc 격리", 14, ACC, KR, "start", 600)
d.t(PATH_X + 16, UP_Y + 56, "user namespace 임시 컨테이너", 13, INK, KR, "start")
d.t(PATH_X + 16, UP_Y + 82, "전제: seccomp·AppArmor 완화", 13, WARN, KR, "start")

d.arrow([(PATH_X + PATH_W + 2, UP_MID), (OUT_X - 2, UP_MID)], ACC, "acc", 1.3)
d.t((PATH_X + PATH_W + OUT_X) // 2, UP_MID - 10, "diff 추출", 13, ACC, KR, "middle")

d.box(OUT_X, UP_Y, OUT_W, PATH_H, PAPER2, RULE, 1.0, 6)
d.t(OUT_X + 16, UP_Y + 28, "A2. OverlayFS 레이어 커밋", 14, ACC, KR, "start", 600)
d.t(OUT_X + 16, UP_Y + 56, "upperdir 변경분 저장", 13, INK, KR, "start")
d.t(OUT_X + 16, UP_Y + 82, "스냅숏터 레이어 생성", 13, MUTED, KR, "start")

# ── 하단 분기: Kaniko (유저스페이스 스냅숏) ─────────────────────
DN_Y = 232
DN_MID = DN_Y + PATH_H // 2

d.arrow([(IN_X + IN_W + 2, IN_Y + 60), (TURN_X, IN_Y + 60), (TURN_X, DN_MID), (PATH_X - 2, DN_MID)], MUTED, "ar", 1.4)

d.box(PATH_X, DN_Y, PATH_W, PATH_H, PAPER2, RULE, 1.0, 6)
d.t(PATH_X + 16, DN_Y + 28, "B1. Kaniko: 직접 실행", 14, INK, KR, "start", 600)
d.t(PATH_X + 16, DN_Y + 56, "빌더 안에서 셸 직접 구동", 13, INK, KR, "start")
d.t(PATH_X + 16, DN_Y + 82, "격리: 외부 Pod 런타임 의존", 13, WARN, KR, "start")

d.arrow([(PATH_X + PATH_W + 2, DN_MID), (OUT_X - 2, DN_MID)], MUTED, "ar", 1.3)
d.t((PATH_X + PATH_W + OUT_X) // 2, DN_MID - 10, "파일 스캔", 13, MUTED, KR, "middle")

d.box(OUT_X, DN_Y, OUT_W, PATH_H, PAPER2, RULE, 1.0, 6)
d.t(OUT_X + 16, DN_Y + 28, "B2. 유저스페이스 tar 생성", 14, INK, KR, "start", 600)
d.t(OUT_X + 16, DN_Y + 56, "변경 파일 스캔 후 패키징", 13, INK, KR, "start")
d.t(OUT_X + 16, DN_Y + 82, "별도 컨테이너·완화 불필요", 13, MUTED, KR, "start")

# 범례
LEG_Y = DN_Y + PATH_H + 28
d.legend(LEG_Y, [
    ("입력 지시어", INFO),
    ("BuildKit 경로", ACC),
    ("Kaniko 경로", MUTED),
    ("보안 전제·한계", WARN),
])

d.save("01-02.run-execution-models.svg")
print("ok gen-01-02.run-execution-models")
