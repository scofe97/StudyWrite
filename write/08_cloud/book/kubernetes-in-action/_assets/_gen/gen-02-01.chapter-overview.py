# 02-01 전체 개요 — 서비스별 VM 배정 한계에서 VM vs 컨테이너, Docker 3요소, 레이어·CoW·Spring 배포까지 4단계 흐름.
# 값 출처: 02-01 본문 (서비스 수백 개, 커널 1개·초 이하, runc·gVisor·Kata·VM, build/push/pull/run, sha256·copy-up, 512MB 한도).
# 타입 스펙: type-steps
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, KR, MONO

W, H = 960, 388
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "KUBERNETES IN ACTION · 02-01 · STEPS",
    "VM 한계에서 컨테이너·Docker·Spring 레이어까지",
    "서비스별 VM 배정 한계(§1)에서 출발해 VM과 컨테이너의 커널·격리 비교(§2), "
    "Docker 3요소 배포 흐름(§3), 이미지 레이어·CoW·Spring 계층 캐시와 512MB 한도(§4·Spring)로 이어지는 4단계 개요.",
    "1절 문제 제기에서 2절 커널·격리 핵심 비교, 3절 Docker 배포, 4절 레이어·CoW·Spring 실무까지 이어집니다",
)

STAGES = [
    ("01", "§1", "1. VM 배정 한계", "서비스 수백 개", "OS 중복 · 패치 부담", False),
    ("02", "§2", "2. VM vs 컨테이너", "커널 1개 · 초 이하", "runc·gVisor·Kata·VM", True),
    ("03", "§3", "3. Docker 3요소", "이미지 · 레지스트리", "build → push/pull → run", False),
    ("04", "§4 · Spring", "4. 레이어·CoW·Spring", "sha256 · copy-up", "계층 캐시 · 512MB 한도", False),
]

N = len(STAGES)
STAGE_W = 224
START_X = (W - N * STAGE_W) // 2  # 32
RAIL_Y = 148
RAIL_H = 44
MED_CY = RAIL_Y + RAIL_H // 2     # 170
MED_R = 22
CARD_Y = 216
CARD_H = 104
LEG_Y = 340
assert H - (LEG_Y + 24) >= 16


def is_ascii(txt):
    return all(ord(ch) < 128 or ch in "·→" for ch in txt)


# 연속 레일 (순서를 표현하므로 단계 사이 화살표 없음)
for i, (num, sec, title, l1, l2, focal) in enumerate(STAGES):
    x = START_X + i * STAGE_W
    cx = x + STAGE_W // 2
    c = ACC if focal else INFO

    if focal:
        d.o.append(
            f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}18" stroke="none"/>'
        )
        d.line(x, RAIL_Y, x + STAGE_W, RAIL_Y, ACC, 1.4)
        d.line(x, RAIL_Y + RAIL_H, x + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.4)
    else:
        fill = PAPER2 if i % 2 == 0 else "#1B222C"
        d.o.append(
            f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{fill}" stroke="none"/>'
        )
        d.line(x, RAIL_Y, x + STAGE_W, RAIL_Y, RULE, 0.9)
        d.line(x, RAIL_Y + RAIL_H, x + STAGE_W, RAIL_Y + RAIL_H, RULE, 0.9)
    if i > 0:
        d.line(x, RAIL_Y, x, RAIL_Y + RAIL_H, RULE, 0.8)

    # 상단 번호·절 표지 + 수직 가이드
    sec_label = f"{num} · {sec}"
    sec_fam = MONO if is_ascii(sec_label) else KR
    d.t(cx, 112, sec_label, 13 if sec_fam == KR else 12, ACC if focal else MUTED, sec_fam, "middle", 600)
    d.line(cx, 120, cx, RAIL_Y - 4, ACC if focal else RULE, 1.0)

    # 레일 중앙 메달리온
    d.o.append(
        f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="{1.6 if focal else 1.1}"/>'
    )
    d.t(cx, MED_CY + 5, num, 13, c, MONO, "middle", 600)

    # 하단 카드
    card_x = x + 8
    card_w = STAGE_W - 16
    if focal:
        d.tone(card_x, CARD_Y, card_w, CARD_H, ACC, r=6, op="12", sw=1.4)
    else:
        d.box(card_x, CARD_Y, card_w, CARD_H, PAPER2, RULE, 0.9, r=6)

    d.t(cx, CARD_Y + 28, title, 13, ACC if focal else INK, KR, "middle", 600)
    l1_asc = is_ascii(l1)
    l2_asc = is_ascii(l2)
    d.t(cx, CARD_Y + 58, l1, 12 if l1_asc else 13, ACC if focal else INFO, MONO if l1_asc else KR, "middle")
    d.t(cx, CARD_Y + 84, l2, 12 if l2_asc else 13, MUTED, MONO if l2_asc else KR, "middle")

d.legend(LEG_Y, [("진행 단계", INFO), ("핵심 비교 (§2 VM vs 컨테이너)", ACC)])
d.save("02-01.chapter-overview.svg")
print("ok 02-01.chapter-overview")
