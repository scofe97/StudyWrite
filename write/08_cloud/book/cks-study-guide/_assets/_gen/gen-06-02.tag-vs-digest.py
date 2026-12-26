# 06-02 §1 — 가변 태그(A1~A4)는 레지스트리 재지정으로 새 해시 이미지가 실행되지만, 불변 다이제스트(B1~B4)는 미존재 해시(NotFound)와 변조 바이트(런타임 해시 검증 실패)를 pull 단계에서 차단한다.
# 본문 근거: 이 노트 ## 1. 「이미지가 바뀌지 않았음을 확인하기」.
# 검증 근거: kind v1.35.0 에서 alpine 인덱스 다이제스트 끝 글자를 c → d 로 바꾼 파드가
#            rpc error: code = NotFound → ErrImagePull → ImagePullBackOff 로 끝나는 것을 확인.
# 공식 근거: kubernetes.io/docs/concepts/containers/images 「Image names」.
# 타입 스펙: type-data-flow — 가변 태그 트랙과 불변 다이제스트 트랙의 페이로드(이름표·해시) 전달과 분기 대조.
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
            x += int(w) + 40


W, H = 880, 560
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 06-02 §1",
    "가변 태그와 불변 다이제스트의 pull 흐름",
    "Pod 매니페스트 image 필드 지정에서 시작해, 위 트랙(A1~A4)은 가변 태그 alpine:3.20 이 레지스트리에서 다른 해시로 재지정돼 새 이미지를 내려받는 흐름이고, "
    "아래 트랙(B1~B4)은 불변 다이제스트 alpine@sha256:d9e8…b6bc 를 containerd 가 조회·검증해 일치 시 Running, "
    "미존재 해시(…b6bd) NotFound 나 변조 바이트 해시 검증 실패 시 ImagePullBackOff 로 차단하는 흐름이다.",
    "태그는 다른 해시로 옮겨지지만, 다이제스트는 미존재 해시나 변조 바이트를 pull 단계에서 차단합니다",
)

# 시작 트리거 (두 트랙 공통 분기점)
d.tone(16, 92, 260, 28, INFO, 6, "14", 1.1)
d.t(146, 111, "시작: Pod image 필드 지정", 12, INK, KR, "middle", 600)

# 시작 -> 트랙 A / 트랙 B 공통 분기선
d.path("M 24 120 L 24 392", MUTED, 1.5)
d.arrow([(24, 200), (50, 200)], MUTED, "ar", 1.5)
d.arrow([(24, 392), (50, 392)], MUTED, "ar", 1.5)


def card(x, y, w, h, title, sub, c, sub_mono=False, focal=False):
    d.tone(x, y, w, h, c, 6, "14", 1.4 if focal else 1.1)
    d.t(x + w / 2, y + h / 2 - 6, title, 13, INK, KR, "middle", 600)
    d.t(x + w / 2, y + h / 2 + 16, sub, 11 if sub_mono else 12, MUTED, MONO if sub_mono else KR, "middle")


# 트랙 A — 가변 태그 (y=132..256)
d.o.append(f'<rect x="52" y="132" width="808" height="124" rx="8" fill="{WARN}08" stroke="{WARN}55" stroke-width="0.9"/>')
d.t(68, 154, "트랙 A · 가변 태그 경로 (alpine:3.20)", 12, WARN, KR, "start", 600)

BW, BH, GAP, X0 = 172, 72, 32, 64
AY = 164
track_a = [
    ("A1 태그 지정", "alpine:3.20", INFO, True),
    ("A2 레지스트리 재지정", "sha256:a1… → b9…", WARN, True),
    ("A3 새 해시 이미지 pull", "고정 해시 미지정", WARN, False),
    ("A4 다른 코드 실행", "매니페스트 변경 없음", BAD, False),
]
a_arrows = [(MUTED, "ar"), (WARN, "warn"), (BAD, "bad")]
for i, (t1, t2, c, mono) in enumerate(track_a):
    x = X0 + i * (BW + GAP)
    card(x, AY, BW, BH, t1, t2, c, sub_mono=mono)
    if i < len(track_a) - 1:
        ac, mk = a_arrows[i]
        d.arrow([(x + BW + 2, AY + BH / 2), (x + BW + GAP - 2, AY + BH / 2)], ac, mk, 1.5)

# 트랙 B — 불변 다이제스트 (y=272..496)
d.o.append(f'<rect x="52" y="272" width="808" height="224" rx="8" fill="{OK}08" stroke="{OK}55" stroke-width="0.9"/>')
d.t(68, 294, "트랙 B · 불변 다이제스트 경로 (alpine@sha256:d9e8…)", 12, OK, KR, "start", 600)

BY = 356
card(64, BY, 156, BH, "B1 다이제스트 고정", "@sha256:d9e8…b6bc", INFO, sub_mono=True)
d.arrow([(222, BY + BH / 2), (250, BY + BH / 2)], MUTED, "ar", 1.5)
card(252, BY, 164, BH, "B2 조회 · 해시 검증", "containerd 요청·재계산", ACC, focal=True)

# 분기 스템(중립) -> 일치(상) / 실패(하)
MID_Y = BY + BH / 2  # 392
d.path(f"M 418 {MID_Y} L 436 {MID_Y}", MUTED, 1.5)
d.arrow([(436, MID_Y), (436, 344), (458, 344)], OK, "ok", 1.5)
d.arrow([(436, MID_Y), (436, 444), (458, 444)], BAD, "bad", 1.5)

# 일치 경로 (B3a -> B4a)
card(460, 312, 208, 64, "B3a 일치 (…b6bc)", "동일 내용 pull", OK)
d.arrow([(670, 344), (698, 344)], OK, "ok", 1.5)
card(700, 312, 148, 64, "B4a Running", "정책: IfNotPresent", OK)

# 실패·차단 경로 (B3b -> B4b): 미존재 조회 실패와 변조 바이트 해시 검증 실패 분리
d.tone(460, 404, 208, 80, BAD, 6, "14", 1.1)
d.t(564, 426, "B3b 미존재 · 변조 실패", 13, INK, KR, "middle", 600)
d.t(564, 448, "미존재(…b6bd): NotFound", 12, MUTED, KR, "middle")
d.t(564, 468, "변조 바이트: 해시 검증 차단", 12, MUTED, KR, "middle")

d.arrow([(670, 444), (698, 444)], BAD, "bad", 1.5)
card(700, 412, 148, 64, "B4b pull 차단", "ImagePullBackOff", BAD, sub_mono=True)

LEG_Y = 512
assert LEG_Y + 48 == H
d.legend(LEG_Y, [("지정·준비", INFO), ("조회·검증", ACC), ("재지정 위험", WARN), ("일치 실행", OK), ("변조·차단", BAD)])
d.save("06-02.tag-vs-digest.svg")
