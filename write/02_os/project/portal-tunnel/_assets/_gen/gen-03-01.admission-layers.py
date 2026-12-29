# 사실 출처: cmd/relay-server/policy/ingress.go:29 · cmd/relay-server/policy/source_limiter.go:38-48 · cmd/relay-server/policy/preauth.go:9-14 · cmd/relay-server/policy/mux.go:40-71 · cmd/relay-server/policy/access.go:57-73 · portal/identity/register_challenge.go:75 · portal/server.go:44-45 · portal/lease.go:35,136-148
# 타입 스펙: type-layers
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, KR, MONO

W, H = 920, 540
d = D(
    W, H,
    "LAYER STACK · RELAY ADMISSION & POLICY",
    "릴레이 5계층 사전 인증·접근 정책 스택",
    "신뢰 프록시 출발지 결정부터 사전 인증 예산, SIWE 검증, 신원 접근 정책, 임대 한도로 이어지는 5단계 수락 스택",
    lead="무거운 서명 검증 전에 L2 사전 인증 예산으로 익명 부하를 차단하고, 이후 신원 리비전과 전송 한도를 집행합니다",
)

# 좌측 방향 표시 (유입 ↓)
d.t(48, 118, "요청 유입", 12, MUTED, KR, "middle", 600)
d.arrow([(48, 132), (48, 444)], MUTED, "ar", 1.3)
d.t(48, 464, "임대 전달", 12, MUTED, KR, "middle", 600)

LX, LW = 104, 792
Y0 = 104
H_LAYER = 64
GAP = 12

LAYERS = [
    ("L1", "출발지 IP 결정", "trustedProxyCIDRs · XFF", "비신뢰 무시", WARN, INFO, False),
    ("L2", "사전 인증 예산", "IP 10/20 · 전역 600/200", "429 Retry-After", BAD, ACC, True),
    ("L3", "SIWE 서명 검증", "바이트 대조 · ecrecover", "400 · 403", BAD, INFO, False),
    ("L4", "신원 접근 정책", "auto/manual · 단조 리비전", "403 · 503", BAD, INFO, False),
    ("L5", "임대 런타임 한도", "인그레스 1024 · 브리지 128", "초과 Close", BAD, INFO, False),
]

for i, (tag, name, detail, rej, rej_col, accent_col, is_focal) in enumerate(LAYERS):
    y = Y0 + i * (H_LAYER + GAP)
    if is_focal:
        d.tone(LX, y, LW, H_LAYER, ACC, r=6, op="18", sw=1.5)
    else:
        fill = PAPER2 if i % 2 == 0 else PAPER
        d.box(LX, y, LW, H_LAYER, fill=fill, stroke=RULE, sw=1.0, r=6)

    # 좌측 계층 번호 태그 (L1~L5)
    tag_stroke = ACC if is_focal else INFO
    d.box(LX + 16, y + 18, 36, 28, fill=PAPER, stroke=tag_stroke, sw=1.0, r=4)
    d.t(LX + 34, y + 36, tag, 12, tag_stroke, MONO, "middle", 600)

    # 계층 이름 (좌)
    d.t(LX + 68, y + 37, name, 14, ACC if is_focal else INK, KR, "start", 600)

    # 정책 기준 (중앙)
    is_ascii = not any("가" <= ch <= "힣" for ch in detail)
    d.t(LX + 276, y + 37, detail, 12, INK if is_focal else MUTED, MONO if is_ascii else KR, "start")

    # 차단·거절 배지 (우측, 상자 내부 여백 확보)
    badge_w = 136
    bx = LX + LW - badge_w - 16
    d.o.append(
        f'<rect x="{bx}" y="{y + 18}" width="{badge_w}" height="28" rx="9" '
        f'fill="{PAPER}" stroke="{rej_col}" stroke-width="1.0"/>'
    )
    rej_ascii = not any("가" <= ch <= "힣" for ch in rej)
    d.t(bx + badge_w // 2, y + 36, rej, 12, rej_col, MONO if rej_ascii else KR, "middle", 600)

# 범례
d.legend(H - 46, [
    ("표준 수락 계층", INFO),
    ("사전 인증 예산 (Focal)", ACC),
    ("헤더 무시·폴백", WARN),
    ("요청 거절·차단", BAD),
])

out_path = Path(__file__).resolve().parent.parent / "03-01.admission-layers.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
