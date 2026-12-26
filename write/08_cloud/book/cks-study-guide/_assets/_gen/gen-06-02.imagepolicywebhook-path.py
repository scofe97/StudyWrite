# 06-02 §2 — ImagePolicyWebhook 의 ImageReview 요청·응답 왕복과 백엔드 장애 시 defaultAllow 분기를 시간순 시퀀스로 보인다.
# 본문 근거: 이 노트 ## 2. 「허용한 레지스트리만 들이기」 › ### ImagePolicyWebhook 구성.
# 검증 근거: kind v1.35.0 에서 백엔드 호스트 미존재 시 defaultAllow 생략·false 는 403 Forbidden,
#            defaultAllow: true 는 파드 생성 허용을 확인.
# 공식 근거: kubernetes.io/docs/reference/access-authn-authz/admission-controllers 「ImagePolicyWebhook」 및
#            kubernetes v1.37.2 plugin/pkg/admission/imagepolicy/admission.go.
# 타입 스펙: type-sequence — kubectl · kube-apiserver · 외부 웹훅 백엔드 3레인 왕복과 ALT 결합 프래그먼트.
import sys; sys.path.insert(0, ".")
from dd import Seq, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class Seq12(Seq):
    """공용 dd.py 수정 없이 폭 880 에서 모든 한글 라벨을 12px 이상 KR 스택으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def lanes(s, names, y0=96, lane_w=216):
        s.LX = {}
        n = len(names)
        span = (s.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 13, INK, KR, "middle", 600)
            s.t(x, y0 + 40, sub, 12, MUTED, MONO if all(ord(ch) < 128 for ch in sub) else KR)
        s.lane_top = y0 + 48
        return s.LX

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(w) + 34


W, H = 880, 760
assert W % 4 == 0 and H % 4 == 0

d = Seq12(
    W, H,
    "CKS STUDY GUIDE · 06-02 §2",
    "ImagePolicyWebhook 요청·응답과 장애 분기",
    "kubectl 파드 생성 요청이 kube-apiserver 를 거쳐 외부 웹훅 백엔드로 ImageReview 를 TLS 전송하고, "
    "정상 HTTP 2xx 응답이면 kube-apiserver 가 TTL 캐시 후 allowed 값으로 판정하며, 타임아웃·DNS·TLS·비-2xx 장애 시 defaultAllow(false 거절 또는 true 통과)로 택일 분기하는 시퀀스 도식이다.",
    "정상 응답은 백엔드의 allowed 값이, 연결·응답 장애는 defaultAllow 기본 설정이 판정합니다",
)

LX = d.lanes([
    ("kubectl", "파드 생성 요청"),
    ("kube-apiserver", "ImagePolicyWebhook"),
    ("외부 웹훅 백엔드", "TLS /validate"),
], 96, 216)

d.rails(696)
K, A, B = LX["kubectl"], LX["kube-apiserver"], LX["외부 웹훅 백엔드"]


def msg(x1, x2, y, label, c=MUTED, mk="ar", dash=None, sub=None):
    dr = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 10 * dr} {y} L {x2 - 12 * dr} {y}", c, 1.5, m=mk, dash=dash)
    d.t((x1 + x2) / 2, y - 10, label, 12, c, KR, "middle", 600)
    if sub:
        d.t((x1 + x2) / 2, y + 18, sub, 12, MUTED, KR, "middle")


# 공통 진입 (1 -> 2)
msg(K, A, 184, "1 시작: Pod 생성 요청", INFO, "info", None, "인증·인가 통과 뒤 어드미션 진입")
msg(A, B, 244, "2 ImageReview (TLS 전송)", ACC, "acc", None, "containers · initContainers 목록")

# ALT 결합 프래그먼트 (정상 응답 vs 장애)
FX, FY, FW, FH = 48, 280, 784, 412
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="6" fill="{INK}08" stroke="{RULE}" stroke-width="1.0"/>')
# ALT 탭 (MONO 11px, MUTED — soft-small 회피)
d.o.append(f'<rect x="{FX}" y="{FY}" width="48" height="22" rx="3" fill="{PAPER}" stroke="{RULE}" stroke-width="1.0"/>')
d.t(FX + 24, FY + 15, "ALT", 11, MUTED, MONO, "middle", 600)

# 정상 영역 (x=148..410 사이 배치로 레인 선 비관통)
d.t(148, 297, "[정상: HTTP 2xx 응답]", 12, OK, KR, "start", 600)
msg(B, A, 336, "3a ImageReview 응답", OK, "ok", "5 4", "allowed: true / false")

# kube-apiserver 내부 TTL 캐시 노트 (캐시 주체 명시)
TW, TH = 224, 28
d.o.append(f'<rect x="{A - TW / 2}" y="{384 - TH / 2}" width="{TW}" height="{TH}" rx="4" fill="{PAPER}"/>')
d.o.append(f'<rect x="{A - TW / 2}" y="{384 - TH / 2}" width="{TW}" height="{TH}" rx="4" fill="{INFO}18" stroke="{INFO}" stroke-width="1.1"/>')
d.t(A, 388, "allowTTL · denyTTL 캐시", 12, INK, KR, "middle", 600)

msg(A, K, 436, "4a 판정 결과 반환", INFO, "info", "5 4", "허용 저장 · 거절 403")

# ALT 영역 구분선
d.line(FX + 8, 468, FX + FW - 8, 468, RULE, 1.0, "5 4")

# 장애 영역
d.t(148, 488, "[장애: 타임아웃 · DNS/TLS · 비-2xx]", 12, BAD, KR, "start", 600)

# 3b: 백엔드에서 되돌아오는 화살표 대신 A -> B 중단(✕)으로 무응답·오류 표현
X_FAIL = B - 68
d.path(f"M {A + 10} 524 L {X_FAIL - 10} 524", BAD, 1.5, dash="5 4")
d.t(X_FAIL, 529, "✕", 14, BAD, KR, "middle", 700)
d.t((A + X_FAIL) / 2, 514, "3b 무응답 · 오류 감지", 12, BAD, KR, "middle", 600)
d.t((A + X_FAIL) / 2, 542, "일시 오류 시 retryBackoff 재시도", 12, MUTED, KR, "middle")

# kube-apiserver 내부 defaultAllow 평가 상자
CW, CH = 204, 28
d.o.append(f'<rect x="{A - CW / 2}" y="{576 - CH / 2}" width="{CW}" height="{CH}" rx="4" fill="{PAPER}"/>')
d.o.append(f'<rect x="{A - CW / 2}" y="{576 - CH / 2}" width="{CW}" height="{CH}" rx="4" fill="{WARN}22" stroke="{WARN}" stroke-width="1.1"/>')
d.t(A, 580, "4b defaultAllow 평가", 12, INK, KR, "middle", 600)

# defaultAllow 상호 배타 택일 분기 (5a vs 5b)
msg(A, K, 624, "5a [false 기본] 403 거절", BAD, "bad", "5 4")
d.line(K + 10, 644, A - 10, 644, RULE, 0.9, "4 4")
msg(A, K, 672, "5b [true] 미검증 파드 허용", WARN, "warn", "5 4")

LEG_Y = 712
assert LEG_Y + 48 == H
d.legend(LEG_Y, [("요청·캐시·반환", INFO), ("웹훅 호출", ACC), ("정상 응답", OK), ("장애·차단", BAD), ("예외 통과", WARN)])
d.save("06-02.imagepolicywebhook-path.svg")
