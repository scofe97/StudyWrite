# 06-02 §3 — Trivy 이미지 스캔에서 패키지 추출·DB 대조 뒤 CRITICAL 검출 여부와 Fixed Version 유무로 조치를 분기하고 교체 후 재스캔으로 되돌아가는 흐름도.
# 본문 근거: 이 노트 ## 3. 「알려진 취약점 스캔하기」.
# 검증 근거: aquasec/trivy:0.76.1 로 alpine:3.13.4 등 세 이미지를 스캔해 Report Summary 와
#            Library·Vulnerability·Severity·Installed Version·Fixed Version 열 및 조치를 확인.
# 공식 근거: trivy.dev/docs/v0.76/guide/target/container_image, guide/scanner/vulnerability.
# 타입 스펙: type-flowchart — 타원 시작/종료, 사각형 처리, 마름모 분기(CRITICAL 유무 · Fixed Version 유무)와 예/아니오 출구, 교체 후 재스캔 복귀.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 880 에서 모든 한글 라벨을 12px(1.36%) 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(w) + 38


W, H = 880, 608
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 06-02 §3",
    "Trivy 취약점 스캔과 조치 분기 흐름",
    "trivy image 명령으로 이미지 레이어에서 OS·언어 패키지 목록을 추출해 취약점 DB 와 대조하고, "
    "CRITICAL 취약점 검출 여부와 Fixed Version 유무에 따라 배포 허용, 패치 이미지 교체 후 재스캔 확인, 배포 차단·파드 삭제로 분기하는 흐름도이다.",
    "패키지를 취약점 DB 와 대조한 뒤, CRITICAL 검출 여부와 수정 버전 유무로 대응을 갈라 정합니다",
)


def node(x, y, w, h, title, sub, c, r=6, sub_mono=False, focal=False):
    d.tone(x, y, w, h, c, r, "14", 1.4 if focal else 1.1)
    d.t(x + w / 2, y + h / 2 - 6, title, 13, INK, KR, "middle", 600)
    d.t(x + w / 2, y + h / 2 + 16, sub, 11 if sub_mono else 12, MUTED, MONO if sub_mono else KR, "middle")


def diamond(cx, cy, dx, dy, line1, line2, c):
    pts = f"{cx},{cy - dy} {cx + dx},{cy} {cx},{cy + dy} {cx - dx},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{c}14" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, cy - 4, line1, 12, INK, KR, "middle", 600)
    d.t(cx, cy + 16, line2, 12, INK, KR, "middle", 600)


# 상단 순차 파이프라인 (1 -> 2 -> 3)
node(24, 132, 224, 60, "1 시작: trivy image", "alpine:3.13.4 · CRITICAL", INFO, r=20, sub_mono=True)
d.arrow([(250, 162), (294, 162)], MUTED, "ar", 1.5)

node(296, 132, 224, 60, "2 패키지 목록 추출", "레이어 · OS / 언어 패키지", INFO, r=6)
d.arrow([(522, 162), (566, 162)], MUTED, "ar", 1.5)

node(568, 132, 268, 60, "3 취약점 DB 대조", "OS 벤더 · GitHub Advisory(GHSA)", ACC, r=6, focal=True)

# 3 -> 4 분기 연결 (직각 경로)
d.arrow([(702, 194), (702, 220), (260, 220), (260, 238)], MUTED, "ar", 1.5)

# 마름모 1: CRITICAL 검출 여부 (cx=260, cy=288, dx=124, dy=48)
diamond(260, 288, 124, 48, "4 CRITICAL", "취약점 검출?", WARN)

# 분기 4 -> 5a (없음 -> 배포 허용)
d.arrow([(386, 288), (564, 288)], OK, "ok", 1.5)
d.t(474, 276, "없음", 12, OK, KR, "middle", 600)
node(568, 256, 268, 64, "5a 배포 허용", "현 DB 기준 CRITICAL 0건", OK, r=20)

# 분기 4 -> 5b (있음 -> Fixed Version 확인)
d.arrow([(260, 338), (260, 386)], BAD, "bad", 1.5)
d.t(274, 368, "있음", 12, BAD, KR, "start", 600)

# 마름모 2: Fixed Version 유무 (cx=260, cy=440, dx=136, dy=52)
diamond(260, 440, 136, 52, "5b Fixed Version", "수정 버전·교체 가능?", INFO)

# 분기 5b -> 6a (있음 -> 패치 이미지 교체)
d.arrow([(398, 440), (464, 440), (464, 400), (564, 400)], OK, "ok", 1.5)
d.t(514, 388, "있음", 12, OK, KR, "middle", 600)
node(568, 366, 268, 68, "6a 패치 이미지 교체", "수정 버전 태그 · digest 고정", OK, r=6)

# 6a -> 1 재스캔 복귀 경로 (직각 우회, 라벨과 선 비겹침)
d.path("M 838 400 L 860 400 L 860 104 L 548 104", OK, 1.5, dash="5 4")
d.t(496, 108, "재스캔 확인", 12, OK, KR, "middle", 600)
d.path("M 444 104 L 136 104 L 136 130", OK, 1.5, m="ok", dash="5 4")

# 분기 5b -> 6b (없음 -> 배포 차단·파드 삭제)
d.arrow([(260, 494), (260, 516), (564, 516)], BAD, "bad", 1.5)
d.t(412, 504, "없음 · 교체 불가", 12, BAD, KR, "middle", 600)
node(568, 468, 268, 68, "6b 배포 차단 · 파드 삭제", "노출 중단 · 완화·예외 문서화", BAD, r=6)

LEG_Y = 560
assert LEG_Y + 48 == H
d.legend(LEG_Y, [("스캔·분기", INFO), ("DB 대조", ACC), ("심각도 판정", WARN), ("허용·교체·재스캔", OK), ("차단·삭제", BAD)])
d.save("06-02.trivy-scan-flow.svg")
