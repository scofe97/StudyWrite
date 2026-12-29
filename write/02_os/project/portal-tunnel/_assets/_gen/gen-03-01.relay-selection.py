# 사실 출처: registry.json:1-12 · portal/discovery/relay_descriptor.go:62 · portal/discovery/relayset.go:224-310,462-477 · portal/discovery/mols.go:24-80,155,239,330-417 · portal/discovery/controller.go:21-86
# 타입 스펙: type-flowchart
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 596
d = D(
    W, H,
    "FLOWCHART · MOLS RELAY SELECTION",
    "다중 릴레이 검증·MOLS 선출·장애 분기",
    "후보 릴레이 디스크립터를 검증하고 MOLS 격자와 P2C 압력으로 최대 3개를 선출한 뒤 장애 유형별로 차단 또는 재선출한다",
    lead="시작: registry·bootstrap·announce 후보 수집 · MOLS 격자 순위화로 쏠림을 분산하고 장애 유형별로 차등 대응합니다",
)


def diamond(cx, cy, hw, hh, c, fill=PAPER2):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{c}" stroke-width="1.2"/>')


def badge(x, y, txt, c):
    d.o.append(
        f'<rect x="{x - 12}" y="{y - 9}" width="24" height="18" rx="9" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="1.0"/>'
    )
    d.t(x, y + 4, txt, 11, c, MONO, "middle", 600)


# 좌표 기준 (4의 배수)
CA = 200   # 좌측 주 흐름 열
CB = 520   # 중앙 분기 열
CC = 788   # 우측 제재 열

# 1. 직각 화살표 (노드 아래 z-order, 최소 길이 36px >= 136/4)
# 1: 시작 -> 다이아몬드 1 (36px)
d.arrow([(CA, 136), (CA, 172)], INFO, "info", 1.3)
# 다이아몬드 1 (아니오) -> 후보 거부 (136px)
d.arrow([(CA + 96, 208), (CB - 88, 208)], BAD, "bad", 1.3)
# 2: 다이아몬드 1 (예) -> MOLS 순위 (Focal, 40px)
d.arrow([(CA, 244), (CA, 284)], ACC, "acc", 1.5)
# 3: MOLS 순위 -> 활성 선출 (40px)
d.arrow([(CA, 344), (CA, 384)], OK, "ok", 1.4)
# 4: 활성 선출 -> 다이아몬드 2 (136px)
d.arrow([(CA + 100, 414), (CB - 84, 414)], WARN, "warn", 1.4)
# 다이아몬드 2 (정상) -> 리버스 풀 유지 (40px)
d.arrow([(CB, 450), (CB, 490)], OK, "ok", 1.4)
# 다이아몬드 2 (MITM) -> 영구 차단 (100px)
d.arrow([(CB + 84, 414), (CC - 84, 414)], BAD, "bad", 1.4)
# 다이아몬드 2 (Runtime) -> 백오프 억제 (36px)
d.arrow([(CB, 378), (CB, 344)], WARN, "warn", 1.4)
# 5: 백오프 억제 -> MOLS 재선출 (132px)
d.arrow([(CB - 88, 314), (CA + 100, 314)], WARN, "warn", 1.4, dash="4 3")

# 2. 노드 배치
# 시작 타원 (rx=20)
d.box(CA - 100, 96, 200, 40, PAPER2, INFO, 1.2, r=20)
d.t(CA, 121, "시작: 후보 수집", 13, INFO, KR, "middle", 600)

# 다이아몬드 1: 서명·충돌 통과?
diamond(CA, 208, 96, 36, INFO)
d.t(CA, 213, "서명·충돌 통과?", 12, INK, KR, "middle", 600)

# 후보 거부
d.box(CB - 88, 180, 176, 56, PAPER2, BAD, 1.2, r=6)
d.t(CB, 204, "후보 거부", 13, BAD, KR, "middle", 600)
d.t(CB, 224, "롤백 · 탈취 · 충돌", 12, MUTED, KR, "middle")

# MOLS 순위화 (Focal)
d.tone(CA - 100, 284, 200, 60, ACC, r=6, op="1C", sw=1.6)
d.t(CA, 308, "MOLS N×N 순위", 13, ACC, KR, "middle", 600)
d.t(CA, 330, "HMAC 키 · P2C Δ0.3", 12, INK, KR, "middle")

# 활성 선출
d.box(CA - 100, 384, 200, 60, PAPER2, OK, 1.2, r=6)
d.t(CA, 408, "활성 풀 선출", 13, OK, KR, "middle", 600)
d.t(CA, 430, "명시 우선 · max 3", 12, INK, KR, "middle")

# 백오프 억제
d.box(CB - 88, 284, 176, 60, PAPER2, WARN, 1.2, r=6)
d.t(CB, 308, "백오프 억제", 13, WARN, KR, "middle", 600)
d.t(CB, 330, "Runtime · Terminal", 12, MUTED, MONO, "middle")

# 다이아몬드 2: 장애 유형?
diamond(CB, 414, 84, 36, WARN)
d.t(CB, 419, "장애 유형?", 12, INK, KR, "middle", 600)

# 영구 차단
d.box(CC - 84, 384, 168, 60, PAPER2, BAD, 1.2, r=6)
d.t(CC, 408, "영구 차단", 13, BAD, KR, "middle", 600)
d.t(CC, 430, "BanRelayURL", 12, MUTED, MONO, "middle")

# 종료 타원 (rx=18)
d.box(CB - 88, 490, 176, 36, PAPER2, OK, 1.2, r=18)
d.t(CB, 513, "리버스 풀 유지", 13, OK, KR, "middle", 600)

# 3. 분기 라벨 및 순서 번호
badge(CA - 24, 154, "1", INFO)
d.t((CA + 96 + CB - 88) // 2, 198, "아니오", 12, BAD, KR, "middle", 600)
badge(CA - 24, 264, "2", ACC)
d.t(CA + 16, 268, "예", 12, ACC, KR, "start", 600)
badge(CA - 24, 364, "3", OK)
badge((CA + 100 + CB - 84) // 2, 396, "4", WARN)
d.t(CB + 16, 366, "Runtime", 12, WARN, MONO, "start", 600)
badge((CA + 100 + CB - 88) // 2, 296, "5", WARN)
d.t((CB + 84 + CC - 84) // 2, 402, "MITM", 12, BAD, MONO, "middle", 600)
d.t(CB - 16, 474, "정상", 12, OK, KR, "end", 600)

# 4. 범례
d.legend(H - 46, [
    ("수집·검증", INFO),
    ("MOLS 순위 (Focal)", ACC),
    ("활성 유지", OK),
    ("억제·재선출", WARN),
    ("거부·영구 차단", BAD),
])

out_path = Path(__file__).resolve().parent.parent / "03-01.relay-selection.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
