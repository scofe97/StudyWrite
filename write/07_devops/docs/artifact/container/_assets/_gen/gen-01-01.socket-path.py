# 타입 스펙: type-architecture
# 01-01 DooD 와 DinD 의 소켓 경로 및 권한 모델
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO, esc


class D13(D):
    """공용 dd.py 를 건드리지 않고 lead·chip·legend 한글 크기를 13px 로 올린다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def chip(s, cx, cy, txt, c=MUTED, size=13, pad=8):
        text_s = str(txt)
        is_kr = any("가" <= ch <= "힣" for ch in text_s)
        w = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in text_s) + pad * 2
        s.o.append(
            f'<rect x="{cx - w / 2:.1f}" y="{cy - 12}" width="{w:.1f}" height="24" rx="4" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>'
        )
        s.t(cx, cy + 5, text_s, size, c, KR if is_kr else MONO)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            lw = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += int(lw) + 48


W, H = 960, 564

d = D13(
    W,
    H,
    "DEVOPS · CONTAINER · 01-01",
    "DooD 와 DinD 의 소켓 제어 경로 및 권한 구조",
    "호스트 구획 안에서 컨테이너 밖 호스트 dockerd 를 공유하는 DooD(A1~A2)와 특권 빌드 컨테이너 안에 내부 dockerd 를 중첩하는 DinD(B1~B2) 권한 구조",
    lead="DooD 호스트 데몬 공유(A1~A2, 상단) vs DinD 컨테이너 내부 특권 데몬(B1~B2, 하단)",
)


def zone(x, y, w, h, label, c=RULE):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{PAPER2}" stroke="{c}" stroke-width="0.9" stroke-dasharray="5 4"/>'
    )
    lw = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in label) + 20
    d.o.append(
        f'<rect x="{x + 16}" y="{y + 4}" width="{lw:.1f}" height="20" rx="2" fill="{PAPER}"/>'
    )
    d.t(x + 16 + lw / 2, y + 18, label, 13, MUTED, KR, "middle", 600)


def alabel(x, y, txt, c=MUTED, bg=PAPER):
    is_kr = any("가" <= ch <= "힣" for ch in txt)
    w = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in txt) + 12
    d.o.append(
        f'<rect x="{x - w / 2:.1f}" y="{y - 14}" width="{w:.1f}" height="18" rx="2" fill="{bg}"/>'
    )
    d.t(x, y, txt, 13, c, KR if is_kr else MONO, "middle", 600)


# ── 상단 구역: DooD (호스트 머신 안에 빌드 컨테이너 중첩, dockerd 는 호스트 측) ──
ZONE1_Y, ZONE1_H = 96, 172
zone(20, ZONE1_Y, 920, ZONE1_H, "DooD · 호스트 머신 (컨테이너 밖 데몬 공유)", ACC)

N1_X, N1_W = 36, 188
N2_X, N2_W = 348, 192
N3_X, N3_W = 732, 192
N_Y1, N_H1 = 136, 112
MID_Y1 = N_Y1 + N_H1 // 2  # 192

# 화살표 (z-order: 박스보다 먼저)
d.arrow([(N1_X + N1_W + 4, MID_Y1), (N2_X - 4, MID_Y1)], ACC, "acc", 1.5)
alabel((N1_X + N1_W + N2_X) // 2, MID_Y1 - 16, "A1 API 요청", ACC)

d.arrow([(N2_X + N2_W + 4, MID_Y1), (N3_X - 4, MID_Y1)], BAD, "bad", 1.5, dash="5 3")
alabel((N2_X + N2_W + N3_X) // 2, MID_Y1 - 16, "A2 악성 run 요청 시", BAD)

# 노드 1: 빌드 컨테이너 (호스트 안에 중첩)
d.box(N1_X, N_Y1, N1_W, N_H1, PAPER, RULE, 1.2, 6)
d.t(N1_X + N1_W // 2, N_Y1 + 28, "빌드 컨테이너", 14, INK, KR, "middle", 600)
d.t(N1_X + N1_W // 2, N_Y1 + 52, "시작: docker CLI", 13, MUTED, KR, "middle")
d.chip(N1_X + N1_W // 2, N_Y1 + 84, "docker.sock 마운트", MUTED, 13)

# 노드 2: 호스트 Docker 데몬 (FOCAL, 컨테이너 밖 호스트)
d.tone(N2_X, N_Y1, N2_W, N_H1, ACC, 6, "14", 1.4)
d.t(N2_X + N2_W // 2, N_Y1 + 28, "호스트 dockerd", 14, ACC, KR, "middle", 600)
d.t(N2_X + N2_W // 2, N_Y1 + 52, "컨테이너 밖 root 상주", 13, INK, KR, "middle")
d.chip(N2_X + N2_W // 2, N_Y1 + 84, "호스트 root 실행", BAD, 13)

# 노드 3: 호스트 파일시스템
d.tone(N3_X, N_Y1, N3_W, N_H1, BAD, 6, "14", 1.3)
d.t(N3_X + N3_W // 2, N_Y1 + 28, "호스트 루트 (/)", 14, BAD, KR, "middle", 600)
d.t(N3_X + N3_W // 2, N_Y1 + 52, "chroot /host sh", 13, INK, MONO, "middle")
d.chip(N3_X + N3_W // 2, N_Y1 + 84, "호스트 탈출 위험", BAD, 13)


# ── 하단 구역: DinD (호스트 머신 > 특권 빌드 컨테이너 > 내부 dockerd 중첩) ──
ZONE2_Y, ZONE2_H = 288, 208
zone(20, ZONE2_Y, 920, ZONE2_H, "DinD · 호스트 머신 (빌드 컨테이너 안 내부 데몬 중첩)", WARN)

# 중첩 컨테이너 외곽 상자 (빌드 컨테이너 --privileged)
CONT_X, CONT_Y, CONT_W, CONT_H = 36, 324, 504, 156
d.tone(CONT_X, CONT_Y, CONT_W, CONT_H, WARN, 6, "0e", 1.3)
d.t(CONT_X + 16, CONT_Y + 24, "빌드 컨테이너 (--privileged)", 14, WARN, KR, "start", 600)

IN1_X, IN1_W = 52, 160
IN2_X, IN2_W = 340, 184
IN_Y, IN_H = 364, 104
MID_Y2 = IN_Y + IN_H // 2  # 416

N6_X, N6_Y, N6_W, N6_H = 732, 360, 192, 112  # center y = 416

# 화살표 (내부 박스·노드 6보다 먼저)
d.arrow([(IN1_X + IN1_W + 4, MID_Y2), (IN2_X - 4, MID_Y2)], INFO, "info", 1.5)
alabel((IN1_X + IN1_W + IN2_X) // 2, MID_Y2 - 16, "B1 특권 기동", INFO)

d.arrow([(CONT_X + CONT_W + 4, MID_Y2), (N6_X - 4, MID_Y2)], WARN, "warn", 1.5)
alabel((CONT_X + CONT_W + N6_X) // 2, MID_Y2 - 16, "B2 장치 접근", WARN)

# 컨테이너 내부 노드 4: 진입점 프로세스
d.box(IN1_X, IN_Y, IN1_W, IN_H, PAPER, RULE, 1.0, 6)
d.t(IN1_X + IN1_W // 2, IN_Y + 24, "컨테이너 진입점", 14, INK, KR, "middle", 600)
d.t(IN1_X + IN1_W // 2, IN_Y + 48, "시작: docker:dind", 13, MUTED, KR, "middle")
d.chip(IN1_X + IN1_W // 2, IN_Y + 76, "--privileged", WARN, 13)

# 컨테이너 내부 노드 5: 내부 dockerd (빌드 컨테이너 안!)
d.tone(IN2_X, IN_Y, IN2_W, IN_H, INFO, 6, "12", 1.2)
d.t(IN2_X + IN2_W // 2, IN_Y + 24, "내부 dockerd", 14, INFO, KR, "middle", 600)
d.t(IN2_X + IN2_W // 2, IN_Y + 48, "컨테이너 안 격리 실행", 13, INK, KR, "middle")
d.chip(IN2_X + IN2_W // 2, IN_Y + 76, "독립 레이어 캐시", MUTED, 13)

# 노드 6: 호스트 커널 및 장치 (컨테이너 밖 호스트)
d.tone(N6_X, N6_Y, N6_W, N6_H, WARN, 6, "12", 1.2)
d.t(N6_X + N6_W // 2, N6_Y + 28, "호스트 커널·장치", 14, WARN, KR, "middle", 600)
d.t(N6_X + N6_W // 2, N6_Y + 52, "모든 /dev 접근 허용", 13, INK, KR, "middle")
d.chip(N6_X + N6_W // 2, N6_Y + 84, "컨테이너 탈출 표면", WARN, 13)


# 범례
LEG_Y = ZONE2_Y + ZONE2_H + 20  # 516
d.legend(
    LEG_Y,
    [
        ("호스트 데몬", ACC),
        ("호스트 장악 위험", BAD),
        ("특권·커널 노출", WARN),
        ("컨테이너 내부 실행", INFO),
    ],
)

d.save("01-01.socket-path.svg")
print("ok gen-01-01.socket-path")
