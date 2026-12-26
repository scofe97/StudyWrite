# 07-01 전체 요약 — 입구 통제를 통과한 침해에 대비해 커널 탐지(Falco)·컨테이너 불변성·API 감사 로그 세 방어 층을 보상 계층으로 보인다.
# 본문 근거: 이 노트 ## 1. 「Falco로 이상 행위 잡기」, ## 2. 「컨테이너를 불변으로 두기」, ## 3. 「감사 로그로 접근 기록하기」.
# 타입 스펙: type-layers — 커널 탐지·컨테이너 불변성·API 감사 세 방어 층이 각자 탐지·차단·기록하는 대상과 남은 한계를 수직 계층으로 쌓아 보인다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 880 에서 lead·legend 한글을 12px 이상으로 유지한다."""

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
            x += int(w) + 44


W, H = 880, 516
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 07-01",
    "실행 중인 클러스터 3축 방어",
    "입구 통제를 통과한 침해에 대비해 1절 Falco 커널 행위 탐지, 2절 불변 컨테이너, "
    "3절 kube-apiserver 감사 로그(None~RequestResponse) 세 보상 계층이 각자 다루는 위협과 남은 한계를 수직 계층으로 보이고 "
    "하단에 3축 상호 보완과 외부 불변 저장(WORM)을 둔다.",
    "세 방어 축은 서로 다른 위치에서 앞 층의 사각지대를 메워 실행 중 침해를 줄입니다",
)

LX, LW = 24, 832

# 상단 침해 전제 띠
d.tone(LX, 96, LW, 36, WARN, 6, "12", 1.1)
d.t(W / 2, 119, "침해 전제: 이미지 검사 · 입구 통제 통과 뒤 실행 중 침입 · 권한 남용", 13, WARN, KR, "middle", 600)

layers = [
    ("§1 커널 탐지", "Falco 행위 분석", "modern_ebpf · override · falco.log",
     "탐지 대상", "셸 실행 · 민감 파일 열람", "경보 전용 · 차단 미수행", INFO),
    ("§2 불변성", "불변 컨테이너", "readOnlyRootFilesystem · emptyDir",
     "차단 대상", "루트 변조 · 패키지 설치", "emptyDir · 메모리 실행", INFO),
    ("§3 API 감사", "감사 로그 추적", "audit.k8s.io/v1 · None~RequestResponse",
     "기록 대상", "API 주체 · 동사 · 대상", "컨테이너 내부 미기록", INFO),
]

BAND_H = 72
STRIDE = 84
Y0 = 148

for idx, (tag, name, mech, role_hdr, target, limit, c) in enumerate(layers):
    y = Y0 + idx * STRIDE
    d.box(LX, y, LW, BAND_H, PAPER2, INFO + "66", 1.1, 8)

    # 좌측 층 인덱스 태그
    d.tone(LX + 12, y + 20, 100, 32, c, 6, "18", 1.1)
    d.t(LX + 62, y + 41, tag, 12, INK, KR, "middle", 600)

    # 층 이름과 구현 수단
    d.t(LX + 128, y + 30, name, 14, INK, KR, "start", 600)
    d.t(LX + 128, y + 54, mech, 11, MUTED, MONO, "start")

    # 수직 구분선
    d.line(LX + 424, y + 12, LX + 424, y + BAND_H - 12, RULE, 0.9)
    d.line(LX + 636, y + 12, LX + 636, y + BAND_H - 12, RULE, 0.9)

    # 층별 역할 대상 (탐지 / 차단 / 기록 분리)
    d.t(LX + 440, y + 28, role_hdr, 12, OK, KR, "start", 600)
    d.t(LX + 440, y + 52, target, 12, INK, KR, "start")

    # 남은 한계
    d.t(LX + 652, y + 28, "남은 한계", 12, WARN, KR, "start", 600)
    d.t(LX + 652, y + 52, limit, 12, MUTED, KR, "start")

# 하단 연동 보완 띠 (단일 focal: ACC)
RES_Y = Y0 + 2 * STRIDE + BAND_H + 16
d.tone(LX, RES_Y, LW, 44, ACC, 6, "14", 1.4)
d.t(LX + 16, RES_Y + 27, "3축 상호 보완", 13, ACC, KR, "start", 600)
d.t(LX + 136, RES_Y + 27, "§1 커널 경보 · §2 쓰기 차단 · §3 API 추적 · 외부 불변 저장(WORM)", 12, INK, KR, "start")

d.legend(468, [("방어 계층", INFO), ("탐지·차단·기록", OK), ("전제·남은 한계", WARN), ("3축 상호 보완", ACC)])
d.save("07-01.chapter-overview.svg")
