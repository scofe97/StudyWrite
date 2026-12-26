# 타입 스펙: type-flowchart
# 01-03.builder-selection-flow — 환경·보안·언어·Dockerfile·완화 조건에 따른 빌더 선택 결정 트리
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER2, KR, MONO

W, H = 960, 772

d = D(W, H, "CONTAINER · 01-03 FLOWCHART",
      "환경과 제약에 따른 빌더 선택 결정 흐름",
      "시작 요청에서 4단계 분기와 보안 완화 조건을 거쳐 적합한 이미지 빌더를 고르는 결정 흐름",
      lead="시작 요청에서 4단계 분기(Pod 실행 → privileged 허용 → JVM 여부 → Dockerfile · 완화 여부)로 도구 선택")

CX = 208
DW = 136
DH = 28
BOX_X = 484
BOX_W = 456
BOX_H = 60
LABEL_X = (CX + DW + BOX_X) // 2

# ── 시작 타원 ──
Y0 = 112
d.box(CX - 112, Y0 - 18, 224, 36, fill=PAPER2, stroke=INFO, sw=1.2, r=18)
d.t(CX, Y0 + 5, "시작: 신규 이미지 빌드", 13, INK, KR, "middle", 600)

# 시작 -> 분기 1
Y1 = 196
d.arrow([(CX, Y0 + 18), (CX, Y1 - DH)], MUTED, "ar", 1.3)

# ── 분기 1: Pod 실행인가? ──
d.o.append(f'<path d="M {CX} {Y1 - DH} L {CX + DW} {Y1} L {CX} {Y1 + DH} L {CX - DW} {Y1} Z" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1"/>')
d.t(CX, Y1 + 5, "1 실행 환경이 Pod 인가?", 13, INK, KR, "middle")

# 분기 1 아니오 -> Docker
d.arrow([(CX + DW, Y1), (BOX_X - 2, Y1)], MUTED, "ar", 1.3)
d.t(LABEL_X, Y1 - 10, "아니오 (VM)", 13, MUTED, KR, "middle")
d.tone(BOX_X, Y1 - BOX_H // 2, BOX_W, BOX_H, INFO, 6, "12", 1.2)
d.t(BOX_X + 16, Y1 - 6, "Docker (docker build · Buildx)", 14, INFO, KR, "start", 600)
d.t(BOX_X + 16, Y1 + 18, "VM 호스트 데몬 직접 활용 · Dockerfile 기반", 13, MUTED, KR, "start")

# 분기 1 예 -> 분기 2
Y2 = 288
d.arrow([(CX, Y1 + DH), (CX, Y2 - DH)], MUTED, "ar", 1.3)
d.t(CX + 16, (Y1 + DH + Y2 - DH) // 2 + 5, "예", 13, MUTED, KR, "start")

# ── 분기 2: privileged 허용? ──
d.o.append(f'<path d="M {CX} {Y2 - DH} L {CX + DW} {Y2} L {CX} {Y2 + DH} L {CX - DW} {Y2} Z" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1"/>')
d.t(CX, Y2 + 5, "2 privileged 허용?", 13, INK, KR, "middle")

# 분기 2 예 -> BuildKit 데몬 / DinD
d.arrow([(CX + DW, Y2), (BOX_X - 2, Y2)], MUTED, "ar", 1.3)
d.t(LABEL_X, Y2 - 10, "예", 13, MUTED, KR, "middle")
d.tone(BOX_X, Y2 - BOX_H // 2, BOX_W, BOX_H, WARN, 6, "12", 1.2)
d.t(BOX_X + 16, Y2 - 6, "BuildKit 데몬 또는 Docker DinD", 14, WARN, KR, "start", 600)
d.t(BOX_X + 16, Y2 + 18, "특권 컨테이너 전제 · 호스트 소켓은 쓰지 않음", 13, MUTED, KR, "start")

# 분기 2 아니오 -> 분기 3
Y3 = 380
d.arrow([(CX, Y2 + DH), (CX, Y3 - DH)], MUTED, "ar", 1.3)
d.t(CX + 16, (Y2 + DH + Y3 - DH) // 2 + 5, "아니오", 13, MUTED, KR, "start")

# ── 분기 3: JVM 기반 앱인가? ──
d.o.append(f'<path d="M {CX} {Y3 - DH} L {CX + DW} {Y3} L {CX} {Y3 + DH} L {CX - DW} {Y3} Z" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1"/>')
d.t(CX, Y3 + 5, "3 JVM 기반 앱인가?", 13, INK, KR, "middle")

# 분기 3 예 -> Jib
d.arrow([(CX + DW, Y3), (BOX_X - 2, Y3)], MUTED, "ar", 1.3)
d.t(LABEL_X, Y3 - 10, "예", 13, MUTED, KR, "middle")
d.tone(BOX_X, Y3 - BOX_H // 2, BOX_W, BOX_H, OK, 6, "12", 1.2)
d.t(BOX_X + 16, Y3 - 6, "Jib (Maven · Gradle 플러그인)", 14, OK, KR, "start", 600)
d.t(BOX_X + 16, Y3 + 18, "Dockerfile 불필요 · Restricted Pod 동작", 13, MUTED, KR, "start")

# 분기 3 아니오 -> 분기 4
Y4 = 472
d.arrow([(CX, Y3 + DH), (CX, Y4 - DH)], MUTED, "ar", 1.3)
d.t(CX + 16, (Y3 + DH + Y4 - DH) // 2 + 5, "아니오", 13, MUTED, KR, "start")

# ── 분기 4: Dockerfile 있는가? ──
d.o.append(f'<path d="M {CX} {Y4 - DH} L {CX + DW} {Y4} L {CX} {Y4 + DH} L {CX - DW} {Y4} Z" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1"/>')
d.t(CX, Y4 + 5, "4 Dockerfile 있는가?", 13, INK, KR, "middle")

# 분기 4 아니오 -> kpack (Restricted 비특권 Pod)
d.arrow([(CX + DW, Y4), (BOX_X - 2, Y4)], MUTED, "ar", 1.3)
d.t(LABEL_X, Y4 - 10, "아니오", 13, MUTED, KR, "middle")
d.tone(BOX_X, Y4 - BOX_H // 2, BOX_W, BOX_H, OK, 6, "12", 1.2)
d.t(BOX_X + 16, Y4 - 6, "kpack (Cloud Native Buildpacks)", 14, OK, KR, "start", 600)
d.t(BOX_X + 16, Y4 + 18, "소스 자동 감지 · Restricted Pod 동작 (pack 제외)", 13, MUTED, KR, "start")

# 분기 4 예 -> 분기 4a (보안 완화 허용?)
Y5 = 564
d.arrow([(CX, Y4 + DH), (CX, Y5 - DH)], MUTED, "ar", 1.3)
d.t(CX + 16, (Y4 + DH + Y5 - DH) // 2 + 5, "예", 13, MUTED, KR, "start")

# ── 분기 4a: 보안 완화 허용? ──
d.o.append(f'<path d="M {CX} {Y5 - DH} L {CX + DW} {Y5} L {CX} {Y5 + DH} L {CX - DW} {Y5} Z" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.1"/>')
d.t(CX, Y5 + 5, "4a 보안 완화 허용?", 13, INK, KR, "middle")

# 분기 4a 예 -> BuildKit rootless / Buildah (Focal)
d.arrow([(CX + DW, Y5), (BOX_X - 2, Y5)], ACC, "acc", 1.4)
d.t(LABEL_X, Y5 - 10, "예 (완화 가능)", 13, ACC, KR, "middle", 600)
d.tone(BOX_X, Y5 - BOX_H // 2, BOX_W, BOX_H, ACC, 6, "16", 1.4)
d.t(BOX_X + 16, Y5 - 6, "BuildKit rootless 또는 Buildah", 14, ACC, KR, "start", 600)
d.t(BOX_X + 16, Y5 + 18, "빌드 전용 네임스페이스 · seccomp 또는 capability 완화", 13, MUTED, KR, "start")

# 분기 4a 아니오 -> 완화 불가 시 출구
Y6 = 656
d.arrow([(CX, Y5 + DH), (CX, Y6), (BOX_X - 2, Y6)], BAD, "bad", 1.3)
d.t(CX + 16, Y5 + DH + 24, "아니오 (불가)", 13, BAD, KR, "start")
d.tone(BOX_X, Y6 - BOX_H // 2, BOX_W, BOX_H, BAD, 6, "12", 1.2)
d.t(BOX_X + 16, Y6 - 6, "BuildKit · Buildah 후보 제외", 14, BAD, KR, "start", 600)
d.t(BOX_X + 16, Y6 + 18, "전용 네임스페이스 분리 또는 kpack · Jib 전환 검토", 13, MUTED, KR, "start")

# 범례
LEG_Y = 712
d.legend(LEG_Y, [
    ("VM 데몬", INFO),
    ("특권 전제", WARN),
    ("Restricted 동작", OK),
    ("보안 완화 필요", ACC),
    ("완화 불가 출구", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-03.builder-selection-flow.svg")
d.save(out_path)
print("ok gen-01-03.builder-selection-flow")
