# 03-01 §1 — kube-apiserver 프로세스 내부(방화벽·L4 LB 통과 후)에서 파드의 Service 목록 조회 한 건이
# 인증·인가에서 어디로 갈리는지, 생성·수정·삭제·연결 요청만 어드미션을 지나는지를 보인다.
# 본문 근거: 이 노트 §1 「API 요청 처리와 접속 경로」·「인가 판정과 어드미션」.
# 공식 근거: kubernetes.io/docs/concepts/security/controlling-access/ — 인증 실패 401, 인가 거부 403,
#            어드미션은 생성·수정·삭제·연결 요청에만 적용되고 읽기에는 적용되지 않음. 요청을 변경(mutating)하거나 검증(validating) 뒤 저장.
#            kubernetes.io/docs/reference/access-authn-authz/authorization/ — 허용·거부 판정은 즉시, 모두 의견 없음이면 403.
# 타입 스펙: type-flowchart — 관문마다 통과·거절·우회로 갈리는 순차 절차가 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 616
d = D(W, H, "CKS STUDY GUIDE · 03-01 §1",
      "API 요청의 세 관문과 조회 요청의 길",
      "방화벽·L4 LB 를 통과해 kube-apiserver 프로세스 내부로 들어온 요청(Bearer 토큰 또는 클라이언트 인증서)이 "
      "인증(401)·인가(403)를 거치고, t23:api-call 의 default services GET 조회는 바인딩이 있으면 어드미션 없이 "
      "ServiceList 를 반환하며, 생성·수정·삭제·연결 요청만 어드미션의 변경·검증을 지나 etcd 에 저장되는 흐름이다.",
      "세 관문은 앞단 방화벽·L4 LB 통과 후 kube-apiserver 내부에서 동작하며, 읽기는 어드미션을 생략합니다")


def box(x, y, w, h, title, lines, c=None, tc=INK):
    if c:
        d.tone(x, y, w, h, c, 8, "12", 1.4)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + w / 2, y + 28, title, 15, tc, KR, "middle", 600)
    for j, (txt, fam, size) in enumerate(lines):
        d.t(x + w / 2, y + 52 + j * 22, txt, size, MUTED, fam)


# kube-apiserver 프로세스 내부 경계 (방화벽·L4 LB 통과 후)
d.o.append(f'<rect x="304" y="104" width="504" height="436" rx="8" fill="{INK}06" stroke="{RULE}" '
           f'stroke-width="1.0" stroke-dasharray="5 4"/>')
d.t(320, 128, "kube-apiserver 프로세스 내부", 13, INK, KR, "start", 600)
d.t(792, 128, "방화벽·L4 LB 통과 후", 13, MUTED, KR, "end")

# 시작 요청 (경계 밖 클라이언트)
box(16, 148, 256, 104, "시작: service-list 요청",
    [("GET …/namespaces/default/services", MONO, 11), ("Bearer 토큰 · 클라이언트 인증서", KR, 13)], INFO)

# 관문 1·2 (kube-apiserver 내부)
box(320, 148, 192, 104, "1 인증",
    [("system:serviceaccount:", MONO, 12), ("t23:api-call", MONO, 12)])
box(556, 148, 176, 104, "2 인가",
    [("services 의 list", KR, 13), ("default 에서 판정", KR, 13)], ACC, ACC)

# 읽기 응답 (경계 밖 반환)
box(836, 148, 148, 104, "ServiceList",
    [("바인딩 있음", KR, 13), ("어드미션 생략", KR, 13)], OK, OK)

d.arrow([(272, 200), (318, 200)], MUTED, "ar", 1.5)
d.arrow([(512, 200), (554, 200)], MUTED, "ar", 1.5)
d.arrow([(732, 180), (834, 180)], OK, "ok", 1.7)

# 거절 자리 (kube-apiserver 내부)
box(320, 292, 192, 80, "401 Unauthorized", [("자격 증명 거절", KR, 13)], BAD, BAD)
box(556, 292, 176, 80, "403 Forbidden", [("바인딩 없음", KR, 13)], BAD, BAD)
d.arrow([(416, 252), (416, 290)], BAD, "bad", 1.5)
d.arrow([(644, 252), (644, 290)], BAD, "bad", 1.5)

# 쓰기·연결 갈래 (kube-apiserver 내부 → 외부 etcd)
d.arrow([(732, 224), (764, 224), (764, 430)], MUTED, "ar", 1.5, dash="5 4")
d.t(748, 404, "생성·수정·삭제·연결 요청", 13, MUTED, KR, "end")
box(608, 432, 176, 88, "3 어드미션", [("변경·검증(쓰기·연결)", KR, 13), ("요청 수정·차단", KR, 13)])
box(384, 432, 176, 88, "즉시 거절", [("어드미션 컨트롤러 중", KR, 13), ("하나라도 거부", KR, 13)], BAD, BAD)
d.arrow([(608, 476), (562, 476)], BAD, "bad", 1.5)

box(860, 432, 100, 88, "etcd", [("검증 후", KR, 13), ("저장", KR, 13)])
d.arrow([(784, 476), (858, 476)], MUTED, "ar", 1.5)

d.legend(564, [("요청", INFO), ("판정 자리", ACC), ("읽기 응답", OK), ("거절", BAD)])
d.save("03-01.request-stages.svg")
