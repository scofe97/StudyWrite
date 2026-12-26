# 타입 스펙: type-quadrant
# 01-03.builder-quadrant — 데몬 유무와 기본 실행 권한 사분면
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 568

d = D(W, H, "CONTAINER · 01-03 QUADRANT",
      "데몬 의존성과 기본 실행 권한 사분면",
      "데몬 유무와 기본 실행 권한에 따른 6종 빌더 배치와 Dockerfile 필요 여부 구분",
      lead="x축 데몬 유무와 y축 기본 실행 권한 기준 배치 · rootless 가능 ≠ PSS 자동 통과")

# 사분면 중심 및 축 설정 (4의 배수 좌표)
CX, CY = 480, 300
X_MIN, X_MAX = 104, 856
Y_MIN, Y_MAX = 128, 444

# 우상단 구역 강조 (rootless + 데몬 없음)
d.box(CX + 12, Y_MIN, X_MAX - CX - 12, CY - Y_MIN - 12, fill=PAPER2, stroke=RULE, sw=0.8, r=8)
d.t(CX + 28, Y_MIN + 24, "rootless · 데몬 없음", 13, OK, KR, "start", 600)

# 축 라인 (중심에서 사방으로 뻗는 직교 화살표)
d.arrow([(CX, CY), (X_MAX, CY)], MUTED, "ar", 1.2)
d.arrow([(CX, CY), (X_MIN, CY)], MUTED, "ar", 1.2)
d.arrow([(CX, CY), (CX, Y_MIN)], MUTED, "ar", 1.2)
d.arrow([(CX, CY), (CX, Y_MAX)], MUTED, "ar", 1.2)

# 축 단부 라벨 (13px KR · y축은 기본 실행 권한)
d.t(X_MAX + 12, CY + 4, "데몬 없음", 13, INK, KR, "start", 600)
d.t(X_MIN - 12, CY + 4, "데몬 필요", 13, INK, KR, "end", 600)
d.t(CX, Y_MIN - 12, "기본 비특권 (rootless)", 13, INK, KR, "middle", 600)
d.t(CX, Y_MAX + 22, "기본 root 실행", 13, INK, KR, "middle", 600)

# 1. Docker (좌하단: 데몬 필요 + 기본 root 실행)
DK_X, DK_Y = 280, 368
d.o.append(f'<circle cx="{DK_X}" cy="{DK_Y}" r="7" fill="{INFO}" stroke="{INK}" stroke-width="1.2"/>')
d.t(DK_X, DK_Y - 18, "Docker (docker build)", 14, INK, KR, "middle", 600)
d.t(DK_X, DK_Y + 24, "기본 root 데몬 · rootless 별도 설정", 13, MUTED, KR, "middle")

# 2. Kaniko (우하단: 데몬 없음 + 기본 root 실행)
KN_X, KN_Y = 676, 368
d.o.append(f'<circle cx="{KN_X}" cy="{KN_Y}" r="7" fill="{WARN}" stroke="{INK}" stroke-width="1.2"/>')
d.t(KN_X, KN_Y - 18, "Kaniko", 14, WARN, KR, "middle", 600)
d.t(KN_X, KN_Y + 24, "일반 빌드 root 필요 · 2025 보관", 13, MUTED, KR, "middle")

# 3. BuildKit (좌상단: 데몬 필요 + 기본 비특권, Focal)
BK_X, BK_Y = 280, 204
d.o.append(f'<circle cx="{BK_X}" cy="{BK_Y}" r="8" fill="{ACC}" stroke="{INK}" stroke-width="1.4"/>')
d.t(BK_X, BK_Y - 20, "BuildKit", 14, ACC, KR, "middle", 600)
d.t(BK_X, BK_Y + 24, "buildkitd 데몬 · rootless 지원", 13, MUTED, KR, "middle")

# 4. Buildah (우상단: 데몬 없음 + 기본 비특권)
BA_X, BA_Y = 684, 176
d.o.append(f'<circle cx="{BA_X}" cy="{BA_Y}" r="7" fill="{OK}" stroke="{INK}" stroke-width="1.2"/>')
d.t(BA_X, BA_Y - 18, "Buildah", 14, OK, KR, "middle", 600)
d.t(BA_X, BA_Y + 22, "fork-exec · user namespace", 13, MUTED, KR, "middle")

# 5. Jib (우상단: 데몬 없음 + 기본 비특권, Dockerfile 불필요 -> 사각형 마커)
JIB_X, JIB_Y = 576, 248
d.o.append(f'<rect x="{JIB_X - 6}" y="{JIB_Y - 6}" width="12" height="12" rx="2" fill="{OK}" stroke="{INK}" stroke-width="1.2"/>')
d.t(JIB_X, JIB_Y - 18, "Jib", 14, INK, KR, "middle", 600)
d.t(JIB_X, JIB_Y + 24, "JVM 플러그인 · 비특권", 13, MUTED, KR, "middle")

# 6. kpack (우상단: 데몬 없음 + 기본 비특권, Dockerfile 불필요 -> 사각형 마커)
KP_X, KP_Y = 748, 248
d.o.append(f'<rect x="{KP_X - 6}" y="{KP_Y - 6}" width="12" height="12" rx="2" fill="{OK}" stroke="{INK}" stroke-width="1.2"/>')
d.t(KP_X, KP_Y - 18, "kpack", 14, INK, KR, "middle", 600)
d.t(KP_X, KP_Y + 24, "Buildpacks · 비root", 13, MUTED, KR, "middle")

# 마커 모양 안내 + PSS 주의 주석
NOTE_Y = 492
d.t(24, NOTE_Y, "● Dockerfile 기반", 13, MUTED, KR, "start")
d.t(168, NOTE_Y, "■ Dockerfile 불필요", 13, MUTED, KR, "start")
d.t(936, NOTE_Y, "※ rootless 가능 ≠ PSS 자동 통과 (보안 프로필 별도 확인)", 13, WARN, KR, "end")

# 범례
LEG_Y = 516
d.legend(LEG_Y, [
    ("비특권 · 데몬", ACC),
    ("비특권 · 무데몬", OK),
    ("기본 root · 데몬", INFO),
    ("보관 (신규 제외)", WARN),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-03.builder-quadrant.svg")
d.save(out_path)
print("ok gen-01-03.builder-quadrant")
