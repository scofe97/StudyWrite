# 06-01 §2 — 멀티 스테이지 빌드는 빌드 단계의 도구를 버리고 산출물 하나만 실행 단계로 복사한다.
# 본문 근거: 이 노트 §2 「멀티 스테이지 빌드」.
# 검증 근거: Docker 29.8.2 · linux/arm64 에서 Go 1.27.3 예제 앱을 단일 단계(golang:1.27.3-alpine3.24)와
#            멀티 스테이지(alpine:3.24 · gcr.io/distroless/static-debian13:nonroot)로 빌드해 크기를 `docker image inspect --format '{{.Size}}'` 로 쟀다.
#            단일 517,414,307 B · alpine 26,982,990 B · distroless 19,831,362 B. distroless 이미지에서 /app/go-sample-app 응답 Hello World 확인.
# 공식 근거: docs.docker.com/build/building/multi-stage/ 「selectively copy artifacts from one stage to another」.
# 타입 스펙: type-flowchart — build 단계(1)가 COPY --from=build(2)로 실행 단계에 바이너리만 넘기고 최종 크기(3)를 비교한다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 880 에서 모든 한글 라벨을 12px(1.36%) 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")

    def pill(s, cx, cy, txt, c=MUTED, size=12, pad=10):
        is_kr = any("가" <= ch <= "힣" for ch in str(txt))
        w = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt)) + pad * 2
        s.o.append(
            f'<rect x="{cx - w / 2:.1f}" y="{cy - 12}" width="{w:.1f}" height="24" rx="9" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>'
        )
        s.t(cx, cy + 4, txt, size, c, KR if is_kr else MONO)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_est = sum(12.0 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 40 + round(w_est)


W, H = 920, 484
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 06-01 §2",
    "멀티 스테이지 빌드가 남기는 것",
    "Go 앱 docker build 에서 시작해 1 build 단계가 CGO_ENABLED=0 정적 컴파일로 테스트와 빌드를 마치고, "
    "2 COPY --from=build 한 줄로 실행 파일 하나만 3 실행 단계(distroless nonroot)로 복사하는 흐름이다. "
    "아래 막대는 단일 단계 517MB, alpine 실행 단계 27MB, distroless 실행 단계 19.8MB 를 같은 비율로 보여 준다.",
    "빌드 도구는 앞 단계에 두고 정적 실행 파일만 복사하면 최종 이미지가 517MB 에서 27MB 이하로 줄어듭니다",
)

# 시작 Cue
d.t(24, 104, "시작: Go 앱 docker build 실행", 12, INFO, KR, "start", 600)

BX, RX, SY, SW, SH = 24, 548, 120, 348, 160

# 1 build 단계
d.tone(BX, SY, SW, SH, INFO, 6, "14", 1.2)
d.t(BX + 14, SY + 26, "1 build 단계", 13, INK, KR, "start", 600)
d.t(BX + 14, SY + 48, "golang:1.27.3-alpine3.24", 12, MUTED, MONO, "start")
d.t(BX + 14, SY + 78, "CGO_ENABLED=0 go test -v", 11, INK, MONO, "start")
d.t(BX + 14, SY + 100, "CGO_ENABLED=0 go build -o /out/go-sample-app .", 11, INK, MONO, "start")
d.pill(BX + 14 + 78, SY + 134, "최종 이미지에서 빠짐", BAD, 12)

# 3 실행 단계 (focal ACC)
d.tone(RX, SY, SW, SH, ACC, 6, "14", 1.4)
d.t(RX + 14, SY + 26, "3 실행 단계 (최종 이미지)", 13, ACC, KR, "start", 600)
d.t(RX + 14, SY + 48, "distroless/static-debian13:nonroot", 11, MUTED, MONO, "start")
d.t(RX + 14, SY + 78, "/app/go-sample-app", 12, INK, MONO, "start")
d.t(RX + 14, SY + 100, "실행 파일 1개 · 비루트(UID 65532)", 12, MUTED, KR, "start")
d.pill(RX + 14 + 68, SY + 134, "최종 이미지에 남음", OK, 12)

# 2 COPY --from=build 화살표
d.arrow([(BX + SW + 2, SY + 80), (RX - 2, SY + 80)], ACC, "acc", 1.6)
d.pill((BX + SW + RX) / 2, SY + 52, "2 COPY --from=build", ACC, 12, pad=8)

# 최종 크기 막대 비교
d.t(24, 316, "최종 크기 비교 (docker inspect, arm64)", 12, MUTED, KR, "start", 600)
bars = [
    ("단일 단계 · golang:1.27.3-alpine3.24", 517.4, "517MB", WARN),
    ("멀티 스테이지 · alpine:3.24", 27.0, "27MB", INFO),
    ("멀티 스테이지 · distroless static", 19.8, "19.8MB", ACC),
]
BX0, SCALE = 304, 0.92
for i, (lab, mb, txt, c) in enumerate(bars):
    y = 344 + i * 32
    d.t(24, y + 4, lab, 12, INK, KR, "start")
    w = max(mb * SCALE, 8)
    d.o.append(
        f'<rect x="{BX0}" y="{y - 10}" width="{w:.1f}" height="20" rx="3" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(BX0 + w + 8, y + 4, txt, 12, INK, MONO, "start", 600)

LEG_Y = 436
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("빌드 도구", INFO),
    ("최종 실행", ACC),
    ("단일 단계", WARN),
    ("제외됨", BAD),
    ("포함됨", OK),
])

d.save("06-01.multi-stage-build.svg")
