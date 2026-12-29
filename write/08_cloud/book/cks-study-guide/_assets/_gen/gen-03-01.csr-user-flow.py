# 03-01 §2 — 개인 키 → CSR → 관리자 승인 → kube-controller-manager CA 개인 키 서명 → 인증서 → kubeconfig 로
# 옮겨 가고, 요청 시 TLS 핸드셰이크(jill.key 소유 증명)와 kube-apiserver CA 공개 키 검증을 거쳐 O=observer 가 권한을 받는다.
# 본문 근거: 이 노트 §2 「인증서 발급」·「kubeconfig 등록과 신원 확인」·「Role·RoleBinding 권한 부여」.
# 공식 근거: kubernetes.io/docs/tasks/tls/certificate-issue-client-csr/ — 키·CSR 파일·CertificateSigningRequest·승인·status.certificate·kubeconfig.
#            kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/ — kube-controller-manager 가 승인된 CSR 에 CA 서명.
#            kubernetes.io/docs/reference/access-authn-authz/authentication/ — --client-ca-file CA 공개 키 검증, CN 이 사용자 이름, O 가 그룹.
# 타입 스펙: type-swimlane — 내 컴퓨터·클러스터·권한 RBAC 세 레인을 오가는 순차 인계와 검증 흐름이 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 700
d = D(W, H, "CKS STUDY GUIDE · 03-01 §2",
      "jill.key 에서 observer 권한까지",
      "내 컴퓨터에서 개인 키 jill.key 와 CSR 파일 jill.csr 을 만들어 제출하면, 클러스터에서 관리자 승인 뒤 "
      "kube-controller-manager 가 CA 개인 키로 서명해 status.certificate 를 발급한다. jill.crt 를 kubeconfig 에 등록해 요청하면 "
      "TLS 핸드셰이크에서 jill.key 소유를 증명하고 kube-apiserver 가 CA 공개 키로 서명을 검증해 CN=jill·O=observer 신원을 추출한다.",
      "개인 키는 로컬에 남고, CA 개인 키 서명 뒤 요청 시 TLS 핸드셰이크와 CA 공개 키 검증으로 신원을 얻습니다")


def box(x, y, w, h, title, lines, c=None):
    if c:
        d.tone(x, y, w, h, c, 6, "12", 1.3 if c == ACC else 1.2)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0)
    if len(lines) == 1:
        d.t(x + w / 2, y + h / 2 - 6, title, 14, ACC if c == ACC else INK, KR, "middle", 600)
        txt, fam = lines[0]
        d.t(x + w / 2, y + h / 2 + 18, txt, 13 if fam == KR else 12, MUTED, fam)
    else:
        d.t(x + w / 2, y + 26, title, 14, ACC if c == ACC else INK, KR, "middle", 600)
        for j, (txt, fam) in enumerate(lines):
            d.t(x + w / 2, y + 48 + j * 18, txt, 13 if fam == KR else 12, MUTED, fam)


# 레인 1: 내 컴퓨터
d.t(12, 108, "내 컴퓨터", 13, INFO, KR, "start", 600)
d.line(12, 276, 976, 276, MUTED, 1.0, "6 5")
d.t(12, 300, "클러스터", 13, MUTED, KR, "start", 600)

box(24, 156, 120, 96, "개인 키", [("jill.key", MONO)], ACC)
box(176, 156, 128, 96, "CSR 파일", [("jill.csr", MONO), ("CN=jill", MONO), ("O=observer", MONO)], INFO)
box(560, 156, 128, 96, "인증서 파일", [("jill.crt", MONO), ("CN=jill", MONO), ("O=observer", MONO)], INFO)
box(768, 156, 208, 96, "kubeconfig", [("users: jill", MONO), ("jill.key · jill.crt", MONO)], INFO)

# 레인 2: 클러스터 (CSR 승인·CA 서명·TLS 검증)
box(24, 340, 208, 96, "CSR 오브젝트 jill",
    [("kube-apiserver-client", MONO), ("usages: client auth", MONO), ("request: base64(CSR)", MONO)])
box(308, 340, 204, 96, "CA 서명",
    [("kube-controller-manager", MONO), ("CA 개인 키로 서명", KR)])
box(544, 340, 160, 96, "서명된 인증서", [("status.certificate", MONO)])
box(768, 340, 208, 96, "TLS 서명 검증",
    [("kube-apiserver", MONO), ("CA 공개 키로 서명 확인", KR)], INFO)

# 레인 1·2 화살표
d.arrow([(144, 204), (174, 204)], MUTED, "ar", 1.5)
d.arrow([(204, 252), (204, 338)], MUTED, "ar", 1.5)
d.arrow([(232, 388), (306, 388)], MUTED, "ar", 1.5)
d.t(270, 376, "관리자 승인", 13, MUTED, KR)
d.arrow([(512, 388), (542, 388)], MUTED, "ar", 1.5)
d.arrow([(624, 340), (624, 254)], MUTED, "ar", 1.5)
d.arrow([(688, 204), (766, 204)], MUTED, "ar", 1.5)

# 개인 키는 내 컴퓨터 안에서만 kubeconfig 로 간다
d.arrow([(84, 156), (84, 128), (872, 128), (872, 154)], ACC, "acc", 1.8)
d.t(478, 118, "개인 키는 로컬에만", 13, ACC, KR)

# kubeconfig → TLS 서명 검증 (개인 키 소유 증명 + CA 공개 키 서명 확인)
d.arrow([(872, 252), (872, 338)], INFO, "info", 1.5, dash="5 4")
d.t(856, 304, "TLS 핸드셰이크", 13, INFO, KR, "end")
d.t(856, 322, "jill.key 소유 증명", 13, INFO, KR, "end")

# TLS 서명 검증 → 인증서의 신원 추출
d.arrow([(872, 436), (872, 476), (188, 476), (188, 534)], INFO, "info", 1.5, dash="5 4")
d.t(520, 464, "신원 추출 (CN·O)", 13, INFO, KR)

# 레인 3: 권한 (클러스터 RBAC)
d.line(12, 492, 976, 492, RULE, 0.8)
d.t(12, 516, "권한 (클러스터 RBAC)", 13, MUTED, KR, "start", 600)
box(24, 536, 188, 84, "인증서의 신원", [("CN=jill", MONO), ("O=observer", MONO)], INFO)
box(284, 536, 144, 84, "그룹", [("observer", MONO)])
box(528, 536, 200, 84, "RoleBinding", [("observer-binding", MONO)])
box(824, 536, 152, 84, "Role observer", [("get·list·watch", MONO)])

d.arrow([(212, 578), (282, 578)], MUTED, "ar", 1.5)
d.arrow([(528, 578), (430, 578)], MUTED, "ar", 1.5)
d.t(478, 566, "subjects", 12, MUTED, MONO)
d.arrow([(728, 578), (822, 578)], MUTED, "ar", 1.5)
d.t(775, 566, "roleRef", 12, MUTED, MONO)

d.legend(652, [("내 컴퓨터·인증서 검증", INFO), ("로컬에만 남는 키", ACC)])
d.save("03-01.csr-user-flow.svg")
