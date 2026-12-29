# 사실 출처: docs/maintainer/architecture.md:33-39 · docs/src/routes/architecture/+page.md:363-398 · portal/overlay/runtime.go:36-46,76,245,570-599 · portal/server.go:612-614
# 타입 스펙: type-architecture
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 512
d = D(
    W, H,
    "ARCHITECTURE · PORTAL & IVNP BOUNDARY",
    "Portal 인가 경계와 IVNP 오버레이 분리",
    "엔드포인트 인가·임대·직접 폴백은 Portal 이 소유하고, 게이트웨이와 인그레스 사이 다중 홉 경로는 IVNP 가 독립 소유한다",
    lead="시작: --overlay 노출 등록 · Portal 은 게이트웨이 선택과 capability 검증에서 멈추고 내부 홉은 IVNP 에 위임합니다",
)


def zone(x, y, w, h, label, c):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="rgba(245,245,245,0.02)" stroke="{c}" stroke-width="1.0" stroke-dasharray="4 4"/>'
    )
    d.t(x + 14, y + 22, label, 12, MUTED, KR, "start", 600)


def badge(x, y, txt, c):
    d.o.append(
        f'<rect x="{x - 12}" y="{y - 9}" width="24" height="18" rx="9" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="1.0"/>'
    )
    d.t(x, y + 4, txt, 11, c, MONO, "middle", 600)


# 1. 소유권 구획 (두 영역 사이 52px 복도 확보: 568..620)
zone(20, 96, 548, 344, "Portal 소유 경계 (인가 · 임대 · 폴백)", INFO)
zone(620, 96, 280, 344, "IVNP 소유 경계 (내부 다중 홉)", WARN)

# 2. 연결선 (직각 화살표, z-order: arrows -> nodes)
# 5: 공개 클라이언트 -> 공개 인그레스 (240px)
d.arrow([(156, 168), (396, 168)], INFO, "info", 1.4)
# 터널 SDK -> 로컬 서비스 (72px, 72/240 = 0.30 > 0.25)
d.arrow([(228, 356), (156, 356)], INFO, "info", 1.4)

# 1: 터널 SDK -> 공개 인그레스 (직접 폴백)
d.arrow([(340, 240), (368, 240), (368, 196), (396, 196)], OK, "ok", 1.4)

# 2: 터널 SDK -> 오버레이 게이트웨이 (위임 capability)
d.arrow([(340, 288), (368, 288), (368, 344), (396, 344)], ACC, "acc", 1.6)

# 3: 오버레이 게이트웨이 -> IVNP 라우터 A
d.arrow([(556, 360), (640, 360)], ACC, "acc", 1.6)

# IVNP 내부 다중 홉 (라우터 A -> B -> C)
d.arrow([(732, 360), (828, 360), (828, 292)], WARN, "warn", 1.2, dash="4 3")
d.arrow([(828, 244), (828, 180), (732, 180)], WARN, "warn", 1.2, dash="4 3")

# 4: IVNP 라우터 C -> 공개 인그레스 (ReverseOffer)
d.arrow([(640, 180), (556, 180)], OK, "ok", 1.4)

# 3. 노드 배치 — Portal 영역
# 공개 클라이언트
d.box(36, 136, 120, 64, PAPER2, INFO, 1.1, r=6)
d.t(96, 164, "공개 클라이언트", 13, INK, KR, "middle", 600)
d.t(96, 186, "HTTPS 요청", 12, MUTED, KR, "middle")

# 로컬 서비스
d.box(36, 324, 120, 64, PAPER2, INFO, 1.1, r=6)
d.t(96, 352, "로컬 서비스", 13, INK, KR, "middle", 600)
d.t(96, 374, "127.0.0.1", 12, MUTED, MONO, "middle")

# 터널 SDK
d.box(228, 212, 112, 168, PAPER2, INFO, 1.2, r=6)
d.t(284, 244, "터널 SDK", 13, INFO, KR, "middle", 600)
d.t(284, 272, "sdk.Exposure", 12, INK, MONO, "middle")
d.t(284, 300, "--overlay", 12, MUTED, MONO, "middle")
d.t(284, 328, "직접·오버레이", 12, MUTED, KR, "middle")
d.t(284, 356, "전환 제어", 12, MUTED, KR, "middle")

# 공개 인그레스
d.box(396, 136, 160, 88, PAPER2, OK, 1.2, r=6)
d.t(476, 164, "공개 인그레스", 13, OK, KR, "middle", 600)
d.t(476, 188, "SNI · 임대 큐", 12, INK, KR, "middle")
d.t(476, 210, "ReverseOffer", 12, MUTED, MONO, "middle")

# 오버레이 게이트웨이 (Focal)
d.tone(396, 300, 160, 112, ACC, r=6, op="1C", sw=1.6)
d.t(476, 328, "오버레이 게이트웨이", 13, ACC, KR, "middle", 600)
d.t(476, 352, "capability 검증", 12, INK, KR, "middle")
d.t(476, 376, "120/m · IP 16", 12, MUTED, MONO, "middle")
d.t(476, 398, "전체 128 슬롯", 12, MUTED, KR, "middle")

# 4. 노드 배치 — IVNP 영역
d.box(640, 336, 92, 48, PAPER2, WARN, 1.1, r=6)
d.t(686, 365, "라우터 A", 13, INK, KR, "middle", 600)

d.box(780, 244, 92, 48, PAPER2, WARN, 1.1, r=6)
d.t(826, 273, "라우터 B", 13, INK, KR, "middle", 600)

d.box(640, 156, 92, 48, PAPER2, WARN, 1.1, r=6)
d.t(686, 185, "라우터 C", 13, INK, KR, "middle", 600)

d.t(760, 420, "내부 홉·토폴로지 은닉", 12, MUTED, KR, "middle")

# 5. 순서 번호·경로 라벨 (경계선과 14px 이상 띄워 복도 중앙 배치)
badge(368, 220, "1", OK)
badge(368, 316, "2", ACC)
badge(594, 336, "3", ACC)
badge(594, 156, "4", OK)
badge(276, 146, "5", INFO)
d.t(276, 190, "HTTPS 인그레스", 12, INFO, KR, "middle")
badge(192, 336, "6", INFO)

# 6. 범례
d.legend(H - 46, [
    ("트래픽·SDK", INFO),
    ("직접 폴백·수락", OK),
    ("오버레이 진입 (Focal)", ACC),
    ("IVNP 내부 홉", WARN),
])

out_path = Path(__file__).resolve().parent.parent / "03-01.overlay-boundary.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
