# 타입 스펙: type-flowchart
# 07-04 §3 Helm init 컨테이너(apply_config.sh)와 본 컨테이너 copy_reference_file() 플러그인 복사 분기 흐름
"""07-04 Helm 3옵션과 copy_reference_file() 조건별 실제 결과 분기 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-04.ref-plugins-helm.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    PAPER2,
    INK,
    MUTED,
    SOFT,
    RULE,
    ACC,
    OK,
    WARN,
    BAD,
    INFO,
    KR,
    MONO,
)


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


class D2(D):
    """공용 dd.py 수정 없이 lead·범례 13px 및 우측 정렬 내부 존 헤더를 적용한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def track_zone_right(self, x, y, w, h, label, rx, c=MUTED):
        """존 제목을 좌측 세로 화살표(CX)와 겹치지 않게 우측 칼럼(rx)에 배치한다."""
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        self.t(rx, y + 22, label, 13, c, KR if is_kr(label) else MONO, "start", 600)

    def merge_dot(self, cx, cy, c=MUTED):
        self.o.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{c}"/>')

    def legend(self, y, items):
        self.line(12, y, self.w - 24, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw


W = 960
CX = 220
DW, DH = 336, 68  # 마름모 x: 52..388
RX, RW, RH = 524, 404, 56  # 결과 카드 x: 524..928 (화살표 136px 확보 → 라벨 여유 충분)

START_Y, START_H = 96, 40

# Zone 1: Helm init 컨테이너 (apply_config.sh)
Z1_X, Z1_Y, Z1_W, Z1_H = 20, 156, 920, 324  # 156..480
D1_Y = 224
M1_Y = 280
D2_Y = 336
B2B_Y, B2B_H = 408, 48  # D2 바닥(370) -> 408 = 38px 연결선 확보
M2_Y = 472

# Zone 2: 본 컨테이너 copy_reference_file()
Z2_X, Z2_Y, Z2_W, Z2_H = 20, 496, 920, 424  # 496..920
D3_Y = 560
D4_Y = 668
D5_Y = 776
END_Y, END_H = 848, 56

LEG_Y = 944
H = LEG_Y + 48  # 992 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0


def draw_diamond(d, cx, cy, label, focal=False):
    pts = f"{cx},{cy - DH // 2} {cx + DW // 2},{cy} {cx},{cy + DH // 2} {cx - DW // 2},{cy}"
    stroke = ACC if focal else RULE
    sw = 1.5 if focal else 1.0
    fill = f"{ACC}16" if focal else PAPER2
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    d.t(cx, cy + 5, label, 13, ACC if focal else INK, KR, "middle", 600)


def draw_action(d, y, title, sub, color):
    d.o.append(f'<rect x="{RX}" y="{y - RH // 2}" width="{RW}" height="{RH}" rx="6" fill="{PAPER}"/>')
    d.tone(RX, y - RH // 2, RW, RH, color, 6, "14", 1.1)
    d.t(RX + 16, y - 5, title, 13, color, KR, "start", 600)
    d.t(RX + 16, y + 17, sub, 13, MUTED, KR if is_kr(sub) else MONO, "start", 400)


d = D2(
    W,
    H,
    "JENKINS · HELM INIT & COPY_REFERENCE_FILE FLOW",
    "Helm init 컨테이너와 copy_reference_file() 플러그인 복사 분기",
    "Pod 기동 시 Helm init 컨테이너(apply_config.sh)의 overwritePlugins·installPlugins·overwritePluginsFromImage 처리와 "
    "본 컨테이너 copy_reference_file()의 PVC 파일 존재·.version_from_image 표지·TRY_UPGRADE_IF_NO_MARKER 조건별 "
    "INSTALLED·UPGRADED·SKIPPED 실제 결과를 추적하는 흐름도",
    lead="예는 오른쪽 분기, 아니오는 아래로 내려가며 표지 없는 기존 PVC 의 SKIPPED 함정을 짚습니다",
)

# 1. 두 영역 존 (우측 헤더 배치 → 좌측 세로 화살표 통과·겹침 0)
d.track_zone_right(Z1_X, Z1_Y, Z1_W, Z1_H, "1단계 · Helm init (apply_config.sh)", RX)
d.track_zone_right(Z2_X, Z2_Y, Z2_W, Z2_H, "2단계 · Docker (jenkins.sh->copy_reference_file)", RX)

# 2. 시작 타원 -> D1
d.o.append(
    f'<rect x="{CX - 168}" y="{START_Y}" width="336" height="{START_H}" rx="20" '
    f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>'
)
d.t(CX, START_Y + 25, "시작: Pod 기동 (ref -> 영속 PVC)", 13, INK, KR, "middle", 600)
d.arrow([(CX, START_Y + START_H), (CX, D1_Y - DH // 2 - 2)], SOFT, "soft", 1.3)

# 3. Zone 1 화살표 (노드보다 먼저 그리기)
mid_r = (CX + DW // 2 + RX) // 2  # (388 + 524) // 2 = 456

# D1: overwritePlugins: true?
d.arrow([(CX + DW // 2, D1_Y), (RX - 2, D1_Y)], WARN, "warn", 1.4)
d.t(mid_r, D1_Y - 12, "예", 13, WARN, KR, "middle", 600)
d.arrow([(CX, D1_Y + DH // 2), (CX, D2_Y - DH // 2 - 2)], SOFT, "soft", 1.3)
d.t(CX - 14, D1_Y + DH // 2 + 18, "아니오", 13, MUTED, KR, "end", 400)
d.arrow([(RX + 36, D1_Y + RH // 2), (RX + 36, M1_Y), (CX + 6, M1_Y)], WARN, "warn", 1.2, dash="4 3")

# D2: installPlugins 비어 있음?
d.arrow([(CX + DW // 2, D2_Y), (RX - 2, D2_Y)], WARN, "warn", 1.4)
d.t(mid_r, D2_Y - 12, "예 (빈 목록)", 13, WARN, KR, "middle", 600)
d.arrow([(CX, D2_Y + DH // 2), (CX, B2B_Y - 2)], INFO, "info", 1.3)
d.t(CX - 14, D2_Y + DH // 2 + 22, "아니오", 13, INFO, KR, "end", 600)
d.arrow([(RX + 36, D2_Y + RH // 2), (RX + 36, M2_Y), (CX + 6, M2_Y)], WARN, "warn", 1.2, dash="4 3")
d.arrow([(CX, B2B_Y + B2B_H), (CX, D3_Y - DH // 2 - 2)], SOFT, "soft", 1.3)

# 4. Zone 2 화살표
# D3: PVC 미존재 또는 .override?
d.arrow([(CX + DW // 2, D3_Y), (RX - 2, D3_Y)], OK, "ok", 1.4)
d.t(mid_r, D3_Y - 12, "예", 13, OK, KR, "middle", 600)
d.arrow([(CX, D3_Y + DH // 2), (CX, D4_Y - DH // 2 - 2)], SOFT, "soft", 1.3)
d.t(CX + 14, D3_Y + DH // 2 + 20, "아니오", 13, MUTED, KR, "start", 400)

# D4 (FOCAL): .version_from_image 표지 있음?
d.arrow([(CX + DW // 2, D4_Y), (RX - 2, D4_Y)], OK, "ok", 1.4)
d.t(mid_r, D4_Y - 12, "예", 13, OK, KR, "middle", 600)
d.arrow([(CX, D4_Y + DH // 2), (CX, D5_Y - DH // 2 - 2)], ACC, "acc", 1.5)
d.t(CX + 14, D4_Y + DH // 2 + 20, "아니오 (UI PVC)", 13, ACC, KR, "start", 600)

# D5: TRY_UPGRADE_IF_NO_MARKER 설정?
d.arrow([(CX + DW // 2, D5_Y), (RX - 2, D5_Y)], WARN, "warn", 1.4)
d.t(mid_r, D5_Y - 12, "예 (값 있음)", 13, WARN, KR, "middle", 600)
d.arrow([(CX, D5_Y + DH // 2), (CX, END_Y - 2)], BAD, "bad", 1.5)
d.t(CX + 14, D5_Y + DH // 2 + 20, "미설정 (기본)", 13, BAD, KR, "start", 600)

# 5. Zone 1 노드 및 합류점
draw_diamond(d, CX, D1_Y, "1 overwritePlugins: true?")
draw_action(d, D1_Y, "1a PVC plugins/* 전체 삭제", "installPlugins 무관 · 수동본 소실", WARN)
d.merge_dot(CX, M1_Y, MUTED)

draw_diamond(d, CX, D2_Y, "2 installPlugins 비어 있음?")
draw_action(d, D2_Y, "2a FromImage 무동작", "폐쇄망 []·false · ref 그대로 전달", WARN)

d.o.append(f'<rect x="{CX - 168}" y="{B2B_Y}" width="336" height="{B2B_H}" rx="6" fill="{PAPER}"/>')
d.tone(CX - 168, B2B_Y, 336, B2B_H, INFO, 6, "14", 1.1)
d.t(CX, B2B_Y + 20, "2b 온라인 목록 다운로드 (init)", 13, INFO, KR, "middle", 600)
d.t(CX, B2B_Y + 40, "FromImage=true 덮음 · false 보존", 13, MUTED, KR, "middle")
d.merge_dot(CX, M2_Y, MUTED)

# 6. Zone 2 노드 및 종결 타원
draw_diamond(d, CX, D3_Y, "3 PVC 미존재 또는 .override?")
draw_action(d, D3_Y, "3a INSTALLED", "복사 + .version_from_image 생성", OK)

draw_diamond(d, CX, D4_Y, "4 .version_from_image 있음?", focal=True)
draw_action(d, D4_Y, "4a UPGRADED 또는 SKIPPED", "수동 수정 없고 상위 버전만 갱신", OK)

draw_diamond(d, CX, D5_Y, "5 TRY_UPGRADE_IF_NO_MARKER?")
draw_action(d, D5_Y, "5a 상위 버전 덮기 시도", "bash -n(false 참) · 의존성 혼재", WARN)

d.o.append(
    f'<rect x="{CX - 184}" y="{END_Y}" width="368" height="{END_H}" rx="20" '
    f'fill="{BAD}14" stroke="{BAD}" stroke-width="1.3"/>'
)
d.t(CX, END_Y + 23, "5b 무오류 SKIPPED (옛 .jpi 잔존)", 13, BAD, KR, "middle", 600)
d.t(CX, END_Y + 44, "3조건 불일치 · 무로그 · plugins/ 정리", 13, MUTED, KR, "middle")

# 7. 범례
d.legend(
    LEG_Y,
    [
        ("정상 반영", OK),
        ("차트 처리", INFO),
        ("주의·함정", WARN),
        ("핵심 분기 (표지)", ACC),
        ("조용한 누락", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-04.ref-plugins-helm.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
