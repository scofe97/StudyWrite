# 06-01 §1 — 같은 Node 26 이 올라가도 베이스 이미지에 따라 들어 있는 도구와 크기가 다르다.
# 본문 근거: 이 노트 §1 「베이스 이미지 선택과 공격 면」.
# 검증 근거: Docker 29.8.2 · linux/arm64 에서 node:latest · node:26-alpine · gcr.io/distroless/nodejs26-debian13:nonroot 를 받아
#            `command -v` 로 sh · bash · apt-get · apk · gcc · git · curl 유무를 확인했고, distroless 에서는 /bin/sh 실행이
#            `stat /bin/sh: no such file or directory` 로 실패하는 것을 확인했다. 크기는 `docker image inspect --format '{{.Size}}'` 값이다.
# 공식 근거: github.com/GoogleContainerTools/distroless 「Distroless images contain only your application and its runtime dependencies」.
# 타입 스펙: type-dp-security-matrix — 세 후보 이미지를 열(1~3)로, 담긴 프로그램과 크기를 행으로 맞대는 비교 격자.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 880 에서 모든 한글 라벨을 12px(1.36%) 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")

    def pill_end(s, rx, cy, txt, c=MUTED, size=12, pad=8):
        is_kr = any("가" <= ch <= "힣" for ch in str(txt))
        w = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt)) + pad * 2
        cx = rx - w / 2
        s.o.append(
            f'<rect x="{rx - w:.1f}" y="{cy - 12}" width="{w:.1f}" height="24" rx="9" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>'
        )
        s.t(cx, cy + 4, txt, size, c, KR if is_kr else MONO)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_est = sum(12.0 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 44 + round(w_est)


W, H = 880, 416
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 06-01 §1",
    "같은 Node 26 이 올라가는 세 베이스 이미지",
    "node:latest, node:26-alpine, distroless nodejs26 세 이미지를 셸, 패키지 관리자, "
    "컴파일러와 git과 curl, 크기의 네 행으로 비교한 도식이다. "
    "오른쪽으로 갈수록 들어 있는 도구가 줄어들고, 크기는 alpine 과 distroless 가 거의 같다.",
    "베이스가 작아질수록 셸과 패키지 관리자가 사라지지만 alpine 과 distroless 의 크기는 거의 같습니다",
)

CW, GAP, X0, Y0, CH = 264, 20, 24, 104, 244
cards = [
    (
        "node:latest", "Debian 13 · Node 26", WARN,
        [("셸", "sh · bash", WARN), ("패키지 관리자", "apt-get", WARN), ("gcc · git · curl", "있음", WARN)],
        "1.78GB",
    ),
    (
        "node:26-alpine", "Alpine · Node 26", INFO,
        [("셸", "sh (busybox)", INFO), ("패키지 관리자", "apk", WARN), ("gcc · git · curl", "없음", OK)],
        "256MB",
    ),
    (
        "distroless nodejs26", "Debian 13 · Node 26", ACC,
        [("셸", "없음", OK), ("패키지 관리자", "없음", OK), ("gcc · git · curl", "없음", OK)],
        "254MB",
    ),
]

for i, (name, sub, c, rows, size) in enumerate(cards):
    x = X0 + i * (CW + GAP)
    d.tone(x, Y0, CW, CH, c, 6, "14", 1.4 if c == ACC else 1.1)
    d.t(x + 14, Y0 + 28, name, 14, ACC if c == ACC else INK, MONO, "start", 600)
    d.t(x + 14, Y0 + 50, sub, 12, MUTED, KR, "start")
    d.line(x + 14, Y0 + 64, x + CW - 14, Y0 + 64, RULE, 0.8)
    for j, (k, v, vc) in enumerate(rows):
        ry = Y0 + 96 + j * 40
        is_kr_k = any("가" <= ch <= "힣" for ch in k)
        d.t(x + 14, ry, k, 12, MUTED, KR if is_kr_k else MONO, "start")
        d.pill_end(x + CW - 14, ry - 4, v, vc, 12)
    d.line(x + 14, Y0 + 204, x + CW - 14, Y0 + 204, RULE, 0.8)
    d.t(x + 14, Y0 + 228, "베이스 크기", 12, MUTED, KR, "start")
    d.t(x + CW - 14, Y0 + 228, size, 13, INK, MONO, "end", 600)

LEG_Y = 368
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("도구 포함(위험)", WARN),
    ("sh (busybox)", INFO),
    ("도구 제거됨", OK),
    ("최소 공격 면(권장)", ACC),
])

d.save("06-01.base-image-contents.svg")
