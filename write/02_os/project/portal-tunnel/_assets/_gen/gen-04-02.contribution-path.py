# 타입 스펙: type-flowchart
# 사실 출처: CONTRIBUTING.md:1-25, AGENTS.md:1-49, .github/workflows/ci.yml:18-98,
#   Makefile:32-56, e2e/ingress_test.go:40, e2e/quic_auth_test.go:81,94,144
import pathlib
import sys

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 920
d = D(
    W, H,
    "PORTAL-TUNNEL · CONTRIBUTION & VERIFICATION FLOWCHART",
    "첫 기여 절차와 검증 관문",
    "로컬 마찰 식별부터 이슈 확인, 표면과 코어 범위 판정, 로컬 검증 사다리, CI와 메인테이너 리뷰까지의 분기 흐름",
    lead="표면 개선은 작은 PR로 빠르게 제안하고, 코어 불변식 변경은 설계 정당화를 먼저 갖춥니다",
)


def diamond(cx, cy, w, h, stroke=RULE, sw=1.2, fill=PAPER2):
    pts = f"{cx},{cy - h / 2:g} {cx + w / 2:g},{cy:g} {cx},{cy + h / 2:g} {cx - w / 2:g},{cy:g}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def oval(cx, cy, w, h, stroke=INFO, sw=1.2):
    d.box(cx - w / 2, cy - h / 2, w, h, fill=PAPER2, stroke=stroke, sw=sw, r=h / 2)


def rect_box(cx, cy, w, h, stroke=RULE, sw=1.2, r=6, fill=PAPER2):
    d.box(cx - w / 2, cy - h / 2, w, h, fill=fill, stroke=stroke, sw=sw, r=r)


CX = 460

# 시작: 로컬 마찰 발견
oval(CX, 116, 224, 40, stroke=INFO, sw=1.2)
d.t(CX, 120, "시작: 로컬 마찰 발견", 12, INK, fam=KR, weight=600)
d.arrow([(CX, 136), (CX, 172)], INFO, "info", 1.4)

# 1. 기존 이슈 확인 분기
diamond(CX, 208, 232, 72, stroke=RULE, sw=1.2)
d.t(CX, 212, "1 기존 이슈?", 12, INK, fam=KR, weight=600)

# 1a. 있음 -> 기존 이슈 보강
d.arrow([(576, 208), (664, 208)], WARN, "warn", 1.4)
d.t(620, 196, "있음", 12, WARN, fam=KR, weight=600)
rect_box(768, 208, 208, 48, stroke=WARN, sw=1.2)
d.t(768, 204, "1a 이슈 댓글 보강", 12, INK, fam=KR, weight=600)
d.t(768, 222, "재현 환경·로그", 12, MUTED, fam=KR)

# 1b. 없음 -> 신규 이슈 등록
d.arrow([(CX, 244), (CX, 280)], INFO, "info", 1.4)
d.t(CX + 12, 266, "없음", 12, INFO, fam=KR, anchor="start", weight=600)
rect_box(CX, 304, 224, 48, stroke=INFO, sw=1.2)
d.t(CX, 300, "1b 신규 이슈 등록", 12, INK, fam=KR, weight=600)
d.t(CX, 318, "원인·오류 로그", 12, MUTED, fam=KR)

# 합류 점 -> 2. 범위 판정
d.line(CX, 328, CX, 352, INFO, 1.4)
d.arrow([(768, 232), (768, 356), (466, 356)], WARN, "warn", 1.4)
d.o.append(f'<circle cx="{CX}" cy="356" r="4" fill="{INK}"/>')
d.arrow([(CX, 360), (CX, 396)], INFO, "info", 1.4)

# 2. Focal: CONTRIBUTING.md 기반 기여 범위 판정
diamond(CX, 436, 280, 80, stroke=ACC, sw=1.4, fill=f"{ACC}14")
d.t(CX, 432, "2 범위 판정", 13, ACC, fam=KR, weight=600)
d.t(CX, 450, "CONTRIBUTING.md", 12, MUTED, fam=MONO)

# 3a. 표면 계층 (좌측)
LX = 224
d.arrow([(320, 436), (LX, 436), (LX, 504)], OK, "ok", 1.4)
d.t(272, 424, "표면", 12, OK, fam=KR, weight=600)
rect_box(LX, 538, 272, 68, stroke=OK, sw=1.2)
d.t(LX, 524, "3a 표면 PR", 13, OK, fam=KR, weight=600)
d.t(LX, 544, "CLI·문서·로그·하네스", 12, MUTED, fam=KR)
d.t(LX, 562, "작은 단위 변경", 12, INK, fam=KR)

# 3b. 코어 계층 (우측)
RX = 696
d.arrow([(600, 436), (RX, 436), (RX, 504)], WARN, "warn", 1.4)
d.t(648, 424, "코어", 12, WARN, fam=KR, weight=600)
rect_box(RX, 538, 272, 68, stroke=WARN, sw=1.2)
d.t(RX, 524, "3b 코어 PR", 13, WARN, fam=KR, weight=600)
d.t(RX, 544, "프로토콜·신원·암호·전송", 12, MUTED, fam=KR)
d.t(RX, 562, "설계 정당화·검토", 12, INK, fam=KR)

# 4. 로컬 검증 사다리
d.arrow([(LX, 572), (LX, 636), (304, 636)], OK, "ok", 1.4)
d.arrow([(RX, 572), (RX, 636), (616, 636)], WARN, "warn", 1.4)
rect_box(CX, 638, 312, 68, stroke=INFO, sw=1.2)
d.t(CX, 624, "4 로컬 검증", 13, INK, fam=KR, weight=600)
d.t(CX, 644, "make vet · lint · go test", 12, MUTED, fam=MONO)
d.t(CX, 662, "macOS 127.0.0.2 분리", 12, WARN, fam=KR)

# 5. PR 제출 및 CI 검증
d.arrow([(CX, 672), (CX, 708)], INFO, "info", 1.4)
rect_box(CX, 734, 344, 52, stroke=INFO, sw=1.2)
d.t(CX, 728, "5 PR · CI 검증", 13, INK, fam=KR, weight=600)
d.t(CX, 748, "verify · tunnel-image · windows-acl", 12, MUTED, fam=MONO)

# 6. 종료: 메인테이너 리뷰 및 병합
d.arrow([(CX, 760), (CX, 796)], OK, "ok", 1.4)
oval(CX, 816, 232, 40, stroke=OK, sw=1.2)
d.t(CX, 820, "6 리뷰 · 병합", 13, OK, fam=KR, weight=600)

# 범례
d.legend(864, [
    ("기본 경로", INFO),
    ("표면 개선 · 통과", OK),
    ("코어 검토 · 주의", WARN),
    ("핵심 판정 관문", ACC),
])

out_svg = str(_HERE.parent / "04-02.contribution-path.svg")
d.save(out_svg)
print(f"saved: {out_svg}")
