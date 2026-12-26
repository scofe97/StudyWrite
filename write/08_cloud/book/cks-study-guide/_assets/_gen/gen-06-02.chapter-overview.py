# 06-02 전체 요약 — 배포 전 이미지 공급망의 무결성·허용 목록·취약점 스캔 세 관문과 실행 뒤 보완(07-01)을 보상 계층으로 보인다.
# 본문 근거: 이 노트 ## 1. 「이미지가 바뀌지 않았음을 확인하기」, ## 2. 「허용한 레지스트리만 들이기」, ## 3. 「알려진 취약점 스캔하기」.
# 타입 스펙: type-layers — 세 관문이 각자 차단하는 위협과 뒤에 남는 한계를 수직 계층으로 쌓고, 실행 뒤 행위 탐지(07-01) 보완 띠를 하단에 둔다.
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
            x += int(w) + 46


W, H = 880, 528
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 06-02",
    "이미지 공급망 3관문 방어",
    "변조·미승인 레지스트리·알려진 CVE 유입 위협에 대비해 1절 무결성·서명, 2절 허용 레지스트리 어드미션, "
    "3절 Trivy 취약점 스캔 세 관문이 각자 차단하는 위협과 남은 한계를 보이고, 실행 뒤 보완(07-01)을 하단에 배치한 계층도이다.",
    "세 관문이 배포 전 위협을 각자 거르고, 실행 뒤 이상 행위는 07-01 이 보완합니다",
)

LX, LW = 24, 832

# 상단 위협 전제 띠
d.tone(LX, 96, LW, 36, WARN, 6, "12", 1.1)
d.t(W / 2, 119, "유입 위협: 태그 변조 · 미승인 외부 이미지 · 알려진 CRITICAL CVE", 13, WARN, KR, "middle", 600)

layers = [
    ("§1 무결성", "다이제스트 고정 · 서명 검증", "image@sha256:… · Cosign / Notation",
     "태그 재지정 · 변조 이미지", "미승인 레지스트리 · 내장 CVE", INFO),
    ("§2 어드미션", "허용 레지스트리 정책 강제", "Gatekeeper · Kyverno · ImagePolicyWebhook",
     "미승인 레지스트리 차단", "defaultAllow: true · CVE", INFO),
    ("§3 취약점", "이미지 CVE 스캔 · 교체", "trivy image --severity CRITICAL",
     "알려진 고위험 패키지", "제로데이 · 실행 중 변조", INFO),
]

BAND_H = 76
STRIDE = 88
Y0 = 148

for idx, (tag, name, mech, block, escape, c) in enumerate(layers):
    y = Y0 + idx * STRIDE
    d.box(LX, y, LW, BAND_H, PAPER2, INFO + "66", 1.1, 8)

    # 좌측 관문 인덱스 태그
    d.tone(LX + 12, y + 22, 96, 32, c, 6, "18", 1.1)
    d.t(LX + 60, y + 43, tag, 12, INK, KR, "middle", 600)

    # 관문 이름과 도구
    d.t(LX + 124, y + 32, name, 14, INK, KR, "start", 600)
    d.t(LX + 124, y + 56, mech, 11, MUTED, MONO, "start")

    # 수직 구분선
    d.line(LX + 416, y + 12, LX + 416, y + BAND_H - 12, RULE, 0.9)
    d.line(LX + 624, y + 12, LX + 624, y + BAND_H - 12, RULE, 0.9)

    # 차단 위협
    d.t(LX + 430, y + 30, "차단 위협", 12, OK, KR, "start", 600)
    d.t(LX + 430, y + 54, block, 12, INK, KR, "start")

    # 남은 한계
    d.t(LX + 638, y + 30, "남은 한계", 12, WARN, KR, "start", 600)
    d.t(LX + 638, y + 54, escape, 12, MUTED, KR, "start")

# 하단 실행 뒤 보완 띠 (단일 focal: ACC)
RES_Y = Y0 + 2 * STRIDE + BAND_H + 16
d.tone(LX, RES_Y, LW, 44, ACC, 6, "14", 1.4)
d.t(LX + 16, RES_Y + 27, "실행 뒤 보완", 13, ACC, KR, "start", 600)
d.t(LX + 128, RES_Y + 27, "런타임 이상 행위 탐지(Falco) · 불변 컨테이너 · 감사 로그 → 07-01 연계", 12, INK, KR, "start")

LEG_Y = 480
assert LEG_Y + 48 == H
d.legend(LEG_Y, [("배포 전 관문", INFO), ("차단 위협", OK), ("위협·남은 한계", WARN), ("실행 뒤 보완", ACC)])
d.save("06-02.chapter-overview.svg")
