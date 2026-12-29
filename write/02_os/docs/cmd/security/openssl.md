---
title: "openssl 참조 시트"
tags: [linux, command, security, tls, pki, openssl, reference]
status: draft
source:
  - "https://docs.openssl.org/3.5/man1/openssl/"
  - "https://docs.openssl.org/3.5/man1/openssl-req/"
  - "https://docs.openssl.org/3.5/man1/openssl-x509/"
  - "https://docs.openssl.org/3.5/man1/openssl-pkcs12/"
  - "https://docs.openssl.org/3.5/man1/openssl-pkey/"
  - "https://docs.openssl.org/3.5/man1/openssl-verify/"
  - "https://docs.openssl.org/3.5/man1/openssl-s_client/"
  - "https://docs.openssl.org/3.5/man1/openssl-s_server/"
  - "https://docs.openssl.org/3.5/man1/openssl-verification-options/"
  - "https://docs.openssl.org/3.5/man3/X509_check_host/"
  - "https://docs.openssl.org/3.5/man5/x509v3_config/"
  - "https://docs.openssl.org/3.5/man7/OSSL_PROVIDER-default/"
  - "https://docs.openssl.org/3.5/man7/OSSL_PROVIDER-legacy/"
  - "https://github.com/openjdk/jdk/blob/jdk-25%2B36/src/java.base/share/classes/sun/security/util/HostnameChecker.java"
  - "로컬 실측: Ubuntu 26.04.1 LTS (arm64) OpenSSL 3.5.5 · uutils coreutils 0.10.0, macOS 26.6.2 Homebrew OpenSSL 3.6.4 · /usr/bin/base64 · LibreSSL 3.3.6 (2026-12-24)"
related:
  - ../README.md
  - ../../proxy/01-04.SSL%20certificate%20chains%C2%B7crt.md
  - ../../network/01-05.%EC%82%AC%EC%84%A4%20Root%20CA%C2%B7%EC%8B%A0%EB%A2%B0%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EB%B0%B0%ED%8F%AC.md
  - ../../../../08_cloud/docs/kubernetes/networking/01-01.Ingress%20TLS%C2%B7Secret%20%EA%B0%B1%EC%8B%A0.md
  - ../../../../01_language/docs/jvm/02-01.JVM%20Truststore%C2%B7Keystore%C2%B7PKCS12.md
  - ../time/date.md
updated: "2026-12-29"
---

# openssl 참조 시트

---

> 사설 인증서 발급, PKCS#12 번들 분리, 만료일·SAN 점검, 개인키·공개키 대조, TLS 체인 검증에 쓰는 `openssl` 명령을 실측 출력과 함께 정리합니다.

## 개요

> `openssl` 은 키 생성, X.509 인증서 발급·조회, PKCS#12 변환, TLS 핸드셰이크 검증을 한 바이너리 안의 하위 명령으로 처리합니다.

대부분의 리눅스 배포판에서 `openssl` 패키지가 제공하는 외부 바이너리(`/usr/bin/openssl`)입니다. 본문 출력은 Ubuntu 26.04.1 LTS(arm64)에서 실측했습니다. OpenSSL 버전은 `3.5.5 27 Jan 2026` 이고 `base64`·`sha256sum` 은 `uutils coreutils 0.10.0` 입니다.

macOS 26.6.2 기본 `/usr/bin/openssl` 은 `LibreSSL 3.3.6` 입니다. `-ext`, `-noenc`, `-legacy`, `-copy_extensions` 같은 OpenSSL 3.x 옵션은 없거나 동작이 다릅니다. 같은 옵션을 쓰려면 Homebrew `openssl@3`(`/opt/homebrew/opt/openssl@3/bin/openssl`)을 씁니다.[^env]



## 핵심 문법

> 첫 번째 인자로 하위 명령을 고르고, 뒤따르는 옵션으로 입출력 형식과 검증 대상을 지정합니다.

아래 예제는 「실습 준비」를 실행한 `/tmp/openssl-sheet` 에서 동작합니다. `$B64` 는 「사설 CA·SAN 인증서 발급」에서 만들고, `s_client` 는 「로컬·원격 체인 검증」의 `s_server` 실행이 먼저 필요합니다.

```bash
# 호출 형태 (man openssl SYNOPSIS)
openssl command [ options ... ] [ parameters ... ]

# SAN 포함 자체 서명 인증서 발급 (사설 CA·SAN 인증서 발급)
openssl req -x509 -newkey rsa:2048 -noenc -keyout self.key -out self.crt -days 30 -subj "/CN=app.example.com" -addext "subjectAltName=DNS:app.example.com,IP:192.0.2.10"

# 인증서 주체·발급자·유효기간·SAN 조회 (만료일·SAN·Secret 점검)
openssl x509 -in server.crt -noout -subject -issuer -dates -ext subjectAltName

# Base64 인코딩된 인증서 파이프 점검 (만료일·SAN·Secret 점검)
echo "$B64" | base64 -d | openssl x509 -noout -dates -ext subjectAltName

# PKCS#12(.pfx) 에서 개인키·리프·중간 CA 분리 (PFX 분리·fullchain 조립)
openssl pkcs12 -in bundle.pfx -nocerts -noenc -passin pass:changeit -out extracted.key
openssl pkcs12 -in bundle.pfx -clcerts -nokeys -passin pass:changeit -out extracted-leaf.crt
openssl pkcs12 -in bundle.pfx -cacerts -nokeys -passin pass:changeit -out extracted-ca.crt

# 인증서와 개인키의 공개키 해시 비교 (개인키·공개키 일치 대조)
openssl x509 -in server.crt -noout -pubkey | sha256sum
openssl pkey -in server.key -pubout | sha256sum

# 로컬 CA 체인 검증과 원격 서버 체인 확인 (로컬·원격 체인 검증)
openssl verify -CAfile root-ca.crt -untrusted inter-ca.crt server.crt
echo | openssl s_client -connect 127.0.0.1:18460 -servername app.example.com -CAfile root-ca.crt -showcerts
```



## 종료 코드

> 대부분의 하위 명령은 성공 시 `0`, 입출력·비밀번호·만료 오류 시 `1` 을 반환합니다. `openssl verify` 는 검증 대상 누락과 체인·호스트명 실패 시 `2`, `-CAfile`·`-untrusted` 읽기 실패 시 `1` 을 돌려줍니다.

아래 명령은 「실습 준비」를 실행한 `/tmp/openssl-sheet` 에서 동작합니다.

```bash
# 0   성공 (s_client 는 -verify_return_error 가 없으면 체인 오류에도 0)
# 1   파일 누락(verify 의 -CAfile·-untrusted 포함), 잘못된 비밀번호, -checkend 만료, s_client -verify_return_error 실패
# 2   openssl verify 검증 대상 파일 누락·인증서 체인·호스트명 검증 실패

openssl x509 -in server.crt -noout; echo $?    # 0

openssl x509 -in missing.crt -noout; echo $?
# Could not open file or uri for loading certificate from missing.crt: No such file or directory / 1

openssl pkcs12 -in bundle.pfx -noout -passin pass:wrongpass; echo $?
# Mac verify error: invalid password? / 1

openssl verify -CAfile root-ca.crt -untrusted missing-inter.crt server.crt; echo $?
# Could not open file or uri for loading untrusted certificates from missing-inter.crt: No such file or directory / 1

openssl verify -CAfile root-ca.crt server.crt; echo $?
```

```bash
# 결과 (openssl verify 실패 시 종료 코드 2)
CN=app.example.com
error 20 at 0 depth lookup: unable to get local issuer certificate
error server.crt: verification failed
2
```

`openssl x509 -checkend` 는 지정한 초 안에 만료되면 `1`, 아니면 `0` 을 반환합니다.[^checkend] `openssl s_client` 는 기본으로 검증 오류가 나도 `0` 으로 끝납니다. 스크립트에서 실패를 잡으려면 `-verify_return_error` 를 붙여야 합니다.[^sclient-man]



## 유스케이스

### 실습 준비

> 아래 블록을 한 번 실행하면 `/tmp/openssl-sheet` 아래에 사설 Root CA, 중간 CA, SAN 포함 서버 인증서, `.pfx` 번들이 모두 만들어집니다.

여기서 만드는 개인키와 비밀번호(`changeit`)는 폐기할 로컬 실습 전용입니다.

```bash
# 작업 디렉터리 생성 (모든 유스케이스에서 사용)
mkdir -p /tmp/openssl-sheet && cd /tmp/openssl-sheet

# 사설 Root CA 생성 (로컬·원격 체인 검증 등 여러 곳에서 사용)
#   -x509       CSR 대신 X.509 인증서를 바로 출력
#   -newkey     새 개인키 생성 (rsa:2048 은 2048비트 RSA)
#   -noenc      개인키를 암호로 감싸지 않음 (기본은 암호화. 3.0+ 에서 -nodes 대체)
#   -keyout     생성한 개인키를 저장할 경로
#   -out        출력 파일 경로
#   -days       유효 기간(일)
#   -subj       인증서 주체(Subject) 지정
#   -addext     X.509 확장 필드 추가 (key=value 형식)
openssl req \
  -x509 \
  -newkey rsa:2048 \
  -noenc \
  -keyout root-ca.key \
  -out root-ca.crt \
  -days 3650 \
  -subj "/CN=Example Root CA" \
  -addext "basicConstraints=critical,CA:TRUE" \
  -addext "keyUsage=critical,keyCertSign,cRLSign" \
  -addext "subjectKeyIdentifier=hash" \
  2>/dev/null

# 중간 CA 개인키·CSR 생성 (PFX 분리·fullchain 조립, 로컬·원격 체인 검증)
openssl req \
  -newkey rsa:2048 \
  -noenc \
  -keyout inter-ca.key \
  -out inter-ca.csr \
  -subj "/CN=Example Intermediate CA" \
  2>/dev/null

# 중간 CA 확장 설정 파일 작성
cat <<'EOF' > inter-ext.cnf
basicConstraints = critical,CA:TRUE,pathlen:0
keyUsage = critical,keyCertSign,cRLSign
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid,issuer
EOF

# Root CA 로 중간 CA 인증서 서명
#   -req               입력을 인증서가 아닌 CSR 로 읽음
#   -in                입력 파일 경로
#   -CA                서명할 CA 인증서
#   -CAkey             서명할 CA 개인키
#   -CAcreateserial    일련번호(.srl) 파일이 없으면 새로 생성
#   -extfile           X.509 확장을 담은 설정 파일
openssl x509 \
  -req \
  -in inter-ca.csr \
  -CA root-ca.crt \
  -CAkey root-ca.key \
  -CAcreateserial \
  -out inter-ca.crt \
  -days 1825 \
  -extfile inter-ext.cnf \
  2>/dev/null

# 서버 개인키·CSR 생성 (만료일·SAN·Secret 점검 등 여러 곳)
openssl req \
  -newkey rsa:2048 \
  -noenc \
  -keyout server.key \
  -out server.csr \
  -subj "/CN=app.example.com" \
  2>/dev/null

# 서버 확장 설정 파일 작성 (SAN 에 DNS·IP 포함)
cat <<'EOF' > server-ext.cnf
basicConstraints = CA:FALSE
keyUsage = critical,digitalSignature,keyEncipherment
extendedKeyUsage = serverAuth
subjectAltName = DNS:app.example.com,DNS:db.example.internal,IP:192.0.2.10
EOF

# 중간 CA 로 서버 인증서 서명
openssl x509 \
  -req \
  -in server.csr \
  -CA inter-ca.crt \
  -CAkey inter-ca.key \
  -CAcreateserial \
  -out server.crt \
  -days 365 \
  -extfile server-ext.cnf \
  2>/dev/null

# 기본 AES-256-CBC PKCS#12 번들 생성 (PFX 분리·fullchain 조립)
#   -export      PKCS#12 파일을 읽지 않고 새로 생성
#   -inkey       번들에 넣을 개인키
#   -certfile    함께 묶을 중간 CA 인증서 파일
#   -passout     출력 번들 비밀번호 지정 (pass: 접두는 인라인 값)
openssl pkcs12 \
  -export \
  -inkey server.key \
  -in server.crt \
  -certfile inter-ca.crt \
  -out bundle.pfx \
  -passout pass:changeit

# 구형 RC2/3DES PKCS#12 번들 생성 (구형 PFX 와 -legacy 옵션)
#   -legacy      legacy 프로바이더를 불러와 RC2/3DES 기본값 사용
openssl pkcs12 \
  -export \
  -legacy \
  -inkey server.key \
  -in server.crt \
  -certfile inter-ca.crt \
  -out legacy.pfx \
  -passout pass:changeit
```

`pass:changeit` 처럼 명령 인자로 비밀번호를 넘기면 프로세스 목록에 노출되므로, 운영 환경에서는 `file:` 또는 `env:` 형식을 씁니다.

### 사설 CA·SAN 인증서 발급

> `-addext` 로 빠르게 **SAN**(Subject Alternative Name, 주체 대체 이름)을 넣습니다. CA 서명 시에는 `-extfile` 로 확장을 고정하거나 검수한 CSR 만 `-copy_extensions` 로 옮깁니다.

```bash
# 자체 서명 인증서에 SAN 을 바로 추가
openssl req \
  -x509 \
  -newkey rsa:2048 \
  -noenc \
  -keyout self.key \
  -out self.crt \
  -days 30 \
  -subj "/CN=app.example.com" \
  -addext "subjectAltName=DNS:app.example.com,DNS:db.example.internal,IP:192.0.2.10" \
  2>/dev/null

# 발급한 자체 서명 인증서의 SAN 확인
#   -noout    PEM 본문 출력을 생략
#   -ext      지정한 X.509 확장 필드만 출력
openssl x509 \
  -in self.crt \
  -noout \
  -ext subjectAltName

# 실습 준비에서 -extfile 로 발급한 서버 인증서의 확장 확인
openssl x509 \
  -in server.crt \
  -noout \
  -ext basicConstraints,keyUsage,extendedKeyUsage,subjectAltName
```

```bash
# 결과
X509v3 Subject Alternative Name: 
    DNS:app.example.com, DNS:db.example.internal, IP Address:192.0.2.10
X509v3 Basic Constraints: 
    CA:FALSE
X509v3 Key Usage: critical
    Digital Signature, Key Encipherment
X509v3 Extended Key Usage: 
    TLS Web Server Authentication
X509v3 Subject Alternative Name: 
    DNS:app.example.com, DNS:db.example.internal, IP Address:192.0.2.10
```

CSR 에 `-addext` 로 넣은 확장은 `openssl x509 -req` 가 기본으로 복사하지 않습니다.[^copy-ext] `-copy_extensions copy` 는 `CA:TRUE` 나 임의 SAN 도 옮기므로 먼저 `req -noout -text` 로 확인합니다.

```bash
# SAN 이 들어 있는 CSR 생성
openssl req \
  -newkey rsa:2048 \
  -noenc \
  -keyout app2.key \
  -out app2.csr \
  -subj "/CN=app.example.com" \
  -addext "subjectAltName=DNS:app.example.com,IP:192.0.2.10" \
  2>/dev/null

# -copy_extensions 를 빼면 CSR 의 확장이 버려짐
openssl x509 \
  -req \
  -in app2.csr \
  -CA inter-ca.crt \
  -CAkey inter-ca.key \
  -CAcreateserial \
  -out app2-dropped.crt \
  -days 365 \
  2>/dev/null
openssl x509 -in app2-dropped.crt -noout -ext subjectAltName    # No extensions in certificate

# 서명 전 CSR 의 Requested Extensions 확인 (-copy_extensions 사용 전 필수)
#   -text    CSR 의 주체·공개키·요청 확장을 사람이 읽는 형식으로 출력
openssl req -in app2.csr -noout -text | sed -n '/Requested Extensions:/,/Signature Algorithm:/p'

# -copy_extensions copy 로 검수한 CSR 의 확장을 유지 (미신뢰 CSR 은 -extfile 사용)
#   -copy_extensions    CSR 의 모든 요청 확장을 서명 결과로 복사 (copy 또는 copyall)
openssl x509 \
  -req \
  -in app2.csr \
  -CA inter-ca.crt \
  -CAkey inter-ca.key \
  -CAcreateserial \
  -out app2-kept.crt \
  -days 365 \
  -copy_extensions copy \
  2>/dev/null
openssl x509 -in app2-kept.crt -noout -ext subjectAltName
```

```bash
# 결과
            Requested Extensions:
                X509v3 Subject Alternative Name: 
                    DNS:app.example.com, IP Address:192.0.2.10
    Signature Algorithm: sha256WithRSAEncryption
X509v3 Subject Alternative Name: 
    DNS:app.example.com, IP Address:192.0.2.10
```

신뢰할 수 없는 CSR 은 `-copy_extensions` 대신 `-extfile` 로 `CA:FALSE` 와 SAN 을 직접 고정합니다.

Kubernetes Secret 의 `tls.crt` 에는 리프와 중간 CA 를 순서대로 묶은 `fullchain` 을 넣어야 합니다.[^ingress-tls] Linux `base64 -w 0` 으로 줄바꿈을 없애며, macOS 차이는 「base64 줄바꿈·fullchain」에 모았습니다.

```bash
# Secret(tls.crt) 용 fullchain 을 줄바꿈 없는 Base64 로 인코딩 (리프 → 중간 CA 순서)
B64=$(cat server.crt inter-ca.crt | base64 -w 0)
echo "len=${#B64}"                               # len=3240
echo "newlines=$(printf '%s' "$B64" | wc -l)"    # newlines=0
```

### 만료일·SAN·Secret 점검

> 로컬 파일, Base64 인코딩된 Kubernetes Secret, 원격 TLS 서버의 인증서 주체·발급자·유효기간·SAN 을 파일 저장 없이 바로 확인합니다.

```bash
# 주체·발급자·유효기간·SAN 한 번에 조회
#   -subject    주체(Subject) DN 출력
#   -issuer     발급자(Issuer) DN 출력
#   -dates      notBefore·notAfter 유효기간 출력
openssl x509 \
  -in server.crt \
  -noout \
  -subject \
  -issuer \
  -dates \
  -ext subjectAltName

# Base64 문자열 생성 후 파이프로 디코딩해 바로 점검 (단독 복사 가능)
B64=$(cat server.crt inter-ca.crt | base64 -w 0)
echo "$B64" | base64 -d | openssl x509 -noout -dates -ext subjectAltName

# 30일·400일 안 만료 여부를 종료 코드로 판정
#   -checkend 초    지정한 초 안에 만료되면 1, 아니면 0
openssl x509 -in server.crt -noout -checkend $((30*86400)); echo $?
openssl x509 -in server.crt -noout -checkend $((400*86400)); echo $?
```

```bash
# 결과 (유효기간은 실행 시각 기준)
subject=CN=app.example.com
issuer=CN=Example Intermediate CA
notBefore=Dec 24 05:33:30 2026 GMT
notAfter=Dec 24 05:33:30 2027 GMT
X509v3 Subject Alternative Name: 
    DNS:app.example.com, DNS:db.example.internal, IP Address:192.0.2.10
notBefore=Dec 24 05:33:30 2026 GMT
notAfter=Dec 24 05:33:30 2027 GMT
X509v3 Subject Alternative Name: 
    DNS:app.example.com, DNS:db.example.internal, IP Address:192.0.2.10
Certificate will not expire
0
Certificate will expire
1
```

`fullchain` 을 넘기면 `openssl x509` 는 첫 장(리프)만 출력합니다. 중간 CA 만료까지 확인하려면 「base64 줄바꿈·fullchain」의 `crl2pkcs7` 파이프를 씁니다.

실제 클러스터의 `kubernetes.io/tls` Secret 은 아래 패턴으로 조회합니다. 이 시트에서는 클러스터 없이 앞의 `$B64` 변수로만 실측했습니다.

```bash
# 실무 패턴 (미실행: 클러스터 이름·네임스페이스 치환 필요)
kubectl get secret <SECRET_NAME> -n <NAMESPACE> -o jsonpath='{.data.tls\.crt}' \
  | base64 -d \
  | openssl x509 -noout -dates -ext subjectAltName
```

실행 중인 원격 TLS 서버의 인증서는 `s_client` 출력을 `x509` 로 파이프해 확인합니다. 이 시트에서는 외부 호스트에 접속하지 않고 로컬 `s_server` 로 같은 파이프를 실측했습니다.

```bash
# 실무 패턴 (미실행: <HOST> 를 운영 도메인으로 치환, 2>/dev/null 은 핸드셰이크 안내 숨김)
#   -connect       접속할 host:port
#   -servername    TLS SNI 호스트명 지정
echo | openssl s_client \
  -connect <HOST>:443 \
  -servername <HOST> \
  2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

만료 시각까지 남은 일수를 숫자로 계산하는 `date -d` 조합은 [date 참조 시트](../time/date.md)에 있습니다.

### PFX 분리·fullchain 조립

> **PKCS#12**(`.pfx`·`.p12`) 번들에서 개인키, 리프 인증서, 중간 CA 인증서를 따로 꺼낸 뒤 프록시용 `fullchain.pem` 을 조립합니다.

```bash
# 개인키 추출
#   -nocerts    인증서를 출력에서 제외
#   -passin     입력 번들 비밀번호 지정
openssl pkcs12 \
  -in bundle.pfx \
  -nocerts \
  -noenc \
  -passin pass:changeit \
  -out extracted.key

# 리프(서버) 인증서만 추출
#   -clcerts    CA 가 아닌 클라이언트·서버 인증서만 출력
#   -nokeys     개인키를 출력에서 제외
openssl pkcs12 \
  -in bundle.pfx \
  -clcerts \
  -nokeys \
  -passin pass:changeit \
  -out extracted-leaf.crt

# 중간 CA 체인 인증서만 추출
#   -cacerts    CA 인증서만 출력
openssl pkcs12 \
  -in bundle.pfx \
  -cacerts \
  -nokeys \
  -passin pass:changeit \
  -out extracted-ca.crt

# 리프 인증서를 맨 앞에 두고 중간 CA 를 이어 붙여 fullchain 생성
cat extracted-leaf.crt extracted-ca.crt > fullchain.pem

# 추출 파일의 헤더·주체·개수 확인
grep -c 'BEGIN CERTIFICATE' extracted-leaf.crt extracted-ca.crt fullchain.pem
head -n 1 extracted.key
openssl x509 -in extracted-leaf.crt -noout -subject -issuer
openssl x509 -in extracted-ca.crt -noout -subject -issuer
```

```bash
# 결과
extracted-leaf.crt:1
extracted-ca.crt:1
fullchain.pem:2
Bag Attributes
subject=CN=app.example.com
issuer=CN=Example Intermediate CA
subject=CN=Example Intermediate CA
issuer=CN=Example Root CA
```

추출된 `extracted.key` 첫 줄에는 `Bag Attributes` 메타데이터가 붙어 있습니다. `openssl pkey` 와 대부분의 프록시는 이 헤더를 건너뜁니다. 순수 PEM 만 받는 도구는 `openssl pkey -in extracted.key -out clean.key` 로 다시 저장하면 됩니다.

OpenSSL 3.0 부터 `-nodes` 는 deprecated 되었으며 `-noenc` 가 공식 대체 옵션입니다.[^noenc] 이번 실측에서 `-nodes` 는 여전히 종료 코드 `0` 으로 동작하지만 신규 스크립트에는 `-noenc` 를 씁니다. 구형 번들에서 `unsupported` 오류가 나면 `-legacy` 를 붙입니다(「구형 PFX 와 -legacy 옵션」).

### 개인키·공개키 일치 대조

> RSA 전용 `rsa -modulus` 대신 `x509 -pubkey` 와 `pkey -pubout` 의 SHA-256 해시를 맞대면 ECDSA 키까지 같은 명령으로 검증됩니다.

```bash
# RSA 인증서와 개인키·다른 키의 공개키 해시 비교
#   -pubkey    인증서의 SubjectPublicKeyInfo 를 PEM 으로 출력
#   -pubout    개인키에서 공개키만 추출해 PEM 으로 출력
openssl x509 -in server.crt -noout -pubkey | sha256sum
openssl pkey -in server.key -pubout | sha256sum
openssl pkey -in inter-ca.key -pubout | sha256sum

# ECDSA 키와 자체 서명 인증서 생성
#   -algorithm    키 알고리즘 지정 (EC 는 타원곡선)
#   -pkeyopt      알고리즘 옵션 (prime256v1 은 P-256 곡선)
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:prime256v1 -out ec.key
openssl req \
  -x509 \
  -new \
  -key ec.key \
  -out ec.crt \
  -days 30 \
  -subj "/CN=app.example.com" \
  -addext "subjectAltName=DNS:app.example.com" \
  2>/dev/null

# 구형 rsa -modulus 는 ECDSA 키에서 실패
openssl rsa -in ec.key -noout -modulus; echo $?    # Not an RSA key / 1

# pkey -pubout 은 ECDSA 키도 동일하게 비교
openssl x509 -in ec.crt -noout -pubkey | sha256sum
openssl pkey -in ec.key -pubout | sha256sum
```

```bash
# 결과 (앞 두 줄 해시가 같으면 한 쌍)
143d4dd19c68c1f6170daf60cdbad8275bafa0d7f39a9486b64a510f5423feae  -
143d4dd19c68c1f6170daf60cdbad8275bafa0d7f39a9486b64a510f5423feae  -
629dc05f5de040b678cfa35cce70906f4f9d54891f227149d4861e4a641f2c98  -
b310ed14fb329ad5a02528532e8c4911647f46daad8cd92aefe8416f79f30278  -
b310ed14fb329ad5a02528532e8c4911647f46daad8cd92aefe8416f79f30278  -
```

`extracted.key` 처럼 `Bag Attributes` 헤더가 붙은 키도 `openssl pkey -pubout` 으로 읽힙니다. 같은 해시(`143d4dd1...`)를 냅니다. macOS 에서는 `sha256sum` 대신 `shasum -a 256` 을 씁니다.

### 로컬·원격 체인 검증

> `openssl verify` 로 디스크의 인증서 사슬과 SAN 을 먼저 점검하고, `openssl s_client` 로 실제 TLS 서버가 내려 주는 체인을 확인합니다.

```bash
# 신뢰 앵커(Root CA)와 비신뢰 중간 CA 를 나눠 로컬 체인 검증
#   -CAfile       신뢰 앵커 CA 인증서 파일
#   -untrusted    체인 조립에만 쓸 중간 CA 파일
openssl verify -CAfile root-ca.crt -untrusted inter-ca.crt server.crt    # server.crt: OK

# 호스트명과 IP 가 인증서 SAN 에 맞는지 검증
#   -verify_hostname    예상 호스트명 대조
#   -verify_ip          예상 IP 주소 대조
openssl verify \
  -CAfile root-ca.crt \
  -untrusted inter-ca.crt \
  -verify_hostname app.example.com \
  server.crt    # server.crt: OK

openssl verify \
  -CAfile root-ca.crt \
  -untrusted inter-ca.crt \
  -verify_ip 192.0.2.10 \
  server.crt    # server.crt: OK

openssl verify \
  -CAfile root-ca.crt \
  -untrusted inter-ca.crt \
  -verify_hostname wrong.example.com \
  server.crt; echo $?
```

```bash
# 결과 (호스트명 불일치 시 error 62, 종료 코드 2)
CN=app.example.com
error 62 at 0 depth lookup: hostname mismatch
error server.crt: verification failed
2
```

로컬에서 `openssl s_server` 를 띄우면 원격 서버 없이 `s_client -showcerts` 를 재현할 수 있습니다. `s_server` 의 `-cert` 는 첫 장만 보냅니다. 중간 CA 는 `-cert_chain` 으로 넘겨야 합니다.[^sserver-chain]

```bash
# 로컬 TLS 서버 기동 (-cert_chain 으로 중간 CA 까지 전송)
#   -accept        수신 포트 지정
#   -cert          서버 리프 인증서 파일
#   -cert_chain    함께 보낼 중간 CA 체인 파일
#   -key           서버 개인키 파일
#   -www           접속 시 상태 HTML 응답 (서버는 계속 실행, kill 로 종료)
openssl s_server -accept 127.0.0.1:18460 -cert server.crt -cert_chain inter-ca.crt -key server.key -www >/dev/null 2>&1 &
SRV_PID=$!
sleep 0.5

# 원격 체인 확인 (echo 로 stdin 을 닫아 명령이 바로 끝나게 함)
#   -showcerts     서버가 보낸 인증서 목록 전체 표시
echo | openssl s_client \
  -connect 127.0.0.1:18460 \
  -servername app.example.com \
  -CAfile root-ca.crt \
  -showcerts 2>&1 \
  | grep -E '^(depth=|verify | [0-9] s:|   i:|Verification:|Verify return code:)'

# 스크립트 판정용: 검증 실패 시 즉시 중단하고 종료 코드 1 반환
#   -verify_return_error    검증 실패를 치명적 오류로 처리해 비정상 종료
#   -brief                  연결 결과 요약만 출력
echo | openssl s_client \
  -connect 127.0.0.1:18460 \
  -servername app.example.com \
  -CAfile root-ca.crt \
  -verify_hostname app.example.com \
  -verify_return_error \
  -brief; echo $?

kill "$SRV_PID" && wait "$SRV_PID" 2>/dev/null || true
```

```bash
# 결과 (depth=2 까지 Root CA 에 닿고 Verify return code: 0)
depth=2 CN=Example Root CA
verify return:1
depth=1 CN=Example Intermediate CA
verify return:1
depth=0 CN=app.example.com
verify return:1
 0 s:CN=app.example.com
   i:CN=Example Intermediate CA
 1 s:CN=Example Intermediate CA
   i:CN=Example Root CA
Verification: OK
Verify return code: 0 (ok)
Connecting to 127.0.0.1
CONNECTION ESTABLISHED
Protocol version: TLSv1.3
Ciphersuite: TLS_AES_256_GCM_SHA384
Peer certificate: CN=app.example.com
Hash used: SHA256
Signature type: rsa_pss_rsae_sha256
Verification: OK
Verified peername: app.example.com
Negotiated TLS1.3 group: X25519MLKEM768
DONE
0
```

운영 서버를 검증할 때 공인 CA 인증서는 `-CAfile` 을 빼 시스템 기본 신뢰 저장소를 씁니다.[^cafile-default] 사설 CA 인증서는 시스템 저장소에 신뢰 앵커가 없으므로 `-CAfile <root-ca.crt>` 를 지정합니다.

```bash
# 실무 패턴 (미실행: <HOST> 를 운영 도메인으로 치환, 공인 CA 기준)
echo | openssl s_client \
  -connect <HOST>:443 \
  -servername <HOST> \
  -verify_hostname <HOST> \
  -verify_return_error \
  -brief

# 사설 CA 서버는 신뢰할 Root CA 파일을 -CAfile 로 지정 (미실행)
echo | openssl s_client \
  -connect <HOST>:443 \
  -servername <HOST> \
  -CAfile <root-ca.crt> \
  -verify_hostname <HOST> \
  -verify_return_error \
  -brief
```

`-connect` 에 DNS 이름을 주면 `-servername` 을 빼도 그 이름을 SNI 로 자동 전송합니다. IP 로 접속할 때 `-servername` 을 빼면 SNI 가 빠집니다. 이때 가상 호스팅이나 Ingress 뒤에서 기본 인증서가 돌아올 수 있습니다.[^sclient-man]



## 주의사항과 동작 원리

### CN 단독 발급과 SAN 누락

> `-subj "/CN=..."` 만 넣고 SAN 을 빼면 최신 브라우저·Go 는 거부합니다. 반면 Java 와 `openssl verify -verify_hostname` 은 DNS SAN 이 없을 때 CN 으로 폴백해 통과시킬 수 있습니다.

```bash
# 확장 파일 없이 서명하면 SAN 이 빠짐
openssl x509 \
  -req \
  -in server.csr \
  -CA inter-ca.crt \
  -CAkey inter-ca.key \
  -CAcreateserial \
  -out server-cn-only.crt \
  -days 365 \
  2>/dev/null

openssl x509 -in server-cn-only.crt -noout -subject -ext subjectAltName
# subject=CN=app.example.com / No extensions in certificate

# 호스트명은 CN 폴백으로 OK 가 떠 오판하기 쉬움
openssl verify \
  -CAfile root-ca.crt \
  -untrusted inter-ca.crt \
  -verify_hostname app.example.com \
  server-cn-only.crt
# server-cn-only.crt: OK

# IP 검증은 SAN 만 보므로 바로 실패 (error 64, 종료 코드 2)
openssl verify \
  -CAfile root-ca.crt \
  -untrusted inter-ca.crt \
  -verify_ip 192.0.2.10 \
  server-cn-only.crt; echo $?
```

```bash
# 결과 (IP 검증 실패)
CN=app.example.com
error 64 at 0 depth lookup: IP address mismatch
error server-cn-only.crt: verification failed
2
```

Python 3.14.4 `ssl` 에서 `hostname_checks_common_name` 의 기본값은 `True` 입니다. `False` 로 두면 이 인증서는 `Hostname mismatch` 오류로 거부됩니다(실측).

Java 는 DNS SAN 이 하나도 없을 때만 CN 으로 폴백합니다.[^java-cn] IP 검증은 SAN 만 보며 CN 을 쓰지 않습니다.

OpenSSL 의 `-verify_hostname` 은 DNS SAN 이 있으면 그것만 대조하고 하나도 없을 때만 CN 으로 폴백합니다.[^verify-opt] 발급 직후에는 `-ext subjectAltName` 으로 SAN 존재를 직접 확인해야 합니다.

### 중간 CA 누락과 오류 20·21

> `.pfx` 에서 `-clcerts` 만 뽑아 서버에 올리면 `depth=0` 에서 오류 `20` 이 먼저 난 뒤 `Verify return code: 21` 로 실패합니다.

오류 코드만으로는 원인이 갈리지 않습니다. 전송된 인증서의 `i:`(발급자)와 `depth` 를 함께 봐야 서버 체인 누락과 클라이언트 신뢰 누락을 구분할 수 있습니다.

```bash
# 중간 CA 없이 리프 인증서만 검증 (error 20, 종료 코드 2 — 출력은 「종료 코드」 참고)
openssl verify -CAfile root-ca.crt extracted-leaf.crt; echo $?

# 서버가 리프만 보낼 때 (depth=0 에서 20 후 최종 21)
openssl s_server -accept 127.0.0.1:18462 -cert extracted-leaf.crt -key extracted.key -www >/dev/null 2>&1 &
SRV_PID=$!
sleep 0.5
echo | openssl s_client \
  -connect 127.0.0.1:18462 \
  -servername app.example.com \
  -CAfile root-ca.crt \
  -showcerts 2>&1 \
  | grep -E '^(depth=|verify | [0-9] s:|   i:|Verification|Verify return code:)'
kill "$SRV_PID" && wait "$SRV_PID" 2>/dev/null || true

# 서버는 fullchain 을 보내는데 클라이언트가 Root CA 를 신뢰하지 않을 때 (depth=1 에서 오류 20)
openssl s_server -accept 127.0.0.1:18461 -cert server.crt -cert_chain inter-ca.crt -key server.key -www >/dev/null 2>&1 &
SRV_PID=$!
sleep 0.5
echo | openssl s_client \
  -connect 127.0.0.1:18461 \
  -servername app.example.com \
  -showcerts 2>&1 \
  | grep -E '^(depth=|verify | [0-9] s:|   i:|Verification|Verify return code:)'
kill "$SRV_PID" && wait "$SRV_PID" 2>/dev/null || true
```

```bash
# 결과 (위: 0번만·i:중간 CA + depth=0 의 20→21 / 아래: 0·1번·마지막 i:Root + depth=1 의 20)
depth=0 CN=app.example.com
verify error:num=20:unable to get local issuer certificate
verify return:1
depth=0 CN=app.example.com
verify error:num=21:unable to verify the first certificate
verify return:1
depth=0 CN=app.example.com
verify return:1
 0 s:CN=app.example.com
   i:CN=Example Intermediate CA
Verification error: unable to verify the first certificate
Verify return code: 21 (unable to verify the first certificate)

depth=1 CN=Example Intermediate CA
verify error:num=20:unable to get local issuer certificate
verify return:1
depth=0 CN=app.example.com
verify return:1
 0 s:CN=app.example.com
   i:CN=Example Intermediate CA
 1 s:CN=Example Intermediate CA
   i:CN=Example Root CA
Verification error: unable to get local issuer certificate
Verify return code: 20 (unable to get local issuer certificate)
```

어느 깊이든 `depth=N` 의 오류 `20` 은 그 인증서의 발급자를 찾지 못할 때 납니다. 전송된 마지막 인증서의 `i:` 가 Root CA 면 클라이언트 신뢰 저장소를 확인합니다. 그 `i:` 가 중간 CA 면 서버 체인 설정을 확인합니다.

위 첫 출력처럼 `0` 번만 보이고 리프의 `i:` 가 중간 CA 인 상태에서 `depth=0` 에 `20` → `21` 이 뜨면 중간 CA 누락입니다. 이때는 `-cacerts` 로 뽑은 파일을 붙여 `fullchain.pem` 으로 바꿔야 합니다. 둘째 출력은 마지막 `1` 번의 `i:` 가 Root CA 여서 클라이언트 신뢰 저장소에 Root CA 가 없는 상태입니다.

서버가 Root CA 까지 보내고 클라이언트가 믿지 않으면 마지막 깊이(여기서는 `depth=2`)에서 오류 `19` 가 납니다. 메시지는 `self-signed certificate in certificate chain` 입니다.

### 구형 PFX 와 -legacy 옵션

> OpenSSL 3.x 는 RC2 로 암호화된 구형 `.pfx` 를 열 때 기본 프로바이더에 알고리즘이 없어 `unsupported` 오류를 냅니다. 3DES 만 쓴 번들은 `-legacy` 없이도 열립니다.

```bash
# -legacy 없이 구형 PKCS#12 번들 조회 (실패, 종료 코드 1)
#   -info    번들의 MAC·암호화 알고리즘과 구성 요소 출력
openssl pkcs12 -in legacy.pfx -info -noout -passin pass:changeit; echo $?

# -legacy 를 붙여 legacy 프로바이더 자동 로드 (성공, 종료 코드 0)
openssl pkcs12 -legacy -in legacy.pfx -info -noout -passin pass:changeit; echo $?
```

```bash
# 결과 (-legacy 없음 → 실패 / -legacy 있음 → 성공)
MAC: sha1, Iteration 2048
MAC length: 20, salt length: 8
PKCS7 Encrypted data: pbeWithSHA1And40BitRC2-CBC, Iteration 2048
Error outputting keys and certificates
E0CC58BEFFFF0000:error:0308010C:digital envelope routines:inner_evp_generic_fetch:unsupported:../crypto/evp/evp_fetch.c:376:Global default library context, Algorithm (RC2-40-CBC : 0), Properties ()
1
MAC: sha1, Iteration 2048
MAC length: 20, salt length: 8
PKCS7 Encrypted data: pbeWithSHA1And40BitRC2-CBC, Iteration 2048
Certificate bag
Certificate bag
PKCS7 Data
Shrouded Keybag: pbeWithSHA1And3-KeyTripleDES-CBC, Iteration 2048
0
```

OpenSSL 3.0 부터는 `-export` 시 `-legacy` 를 빼면 기본 암호화가 `AES_256_CBC` 와 `PBKDF2` 입니다.[^legacy] 3DES 는 기본 프로바이더에 있어 `-legacy` 없이 열립니다. Windows IIS 나 구형 Java 가 내보낸 `RC2-40-CBC` 번들은 `-legacy` 로 풉니다. 이때 시스템에 `legacy.so` 모듈이 설치돼 있어야 합니다.[^legacy]

### base64 줄바꿈·fullchain

> Linux `base64` 는 기본으로 76자마다 줄을 바꾸고, `openssl x509` 는 여러 인증서가 묶인 `fullchain.pem` 에서 첫 번째 인증서만 출력합니다.

```bash
# Linux 기본 base64 는 76자마다 줄바꿈 (23줄) vs -w 0 (한 줄, 개행 없음)
base64 < server.crt | wc -l          # 23
base64 -w 0 < server.crt | wc -l     # 0

# macOS /usr/bin/base64 는 기본으로 줄을 바꾸지 않음 (1줄)
# printf '%0.sA' {1..100} | /usr/bin/base64 | wc -l       # 1
# printf '%0.sA' {1..100} | /usr/bin/base64 -b 0 | wc -l  # 1

# fullchain.pem 에는 2장이 들어 있지만 openssl x509 는 첫 장(리프)만 출력
grep -c 'BEGIN CERTIFICATE' fullchain.pem                 # 2
openssl x509 -in fullchain.pem -noout -subject -issuer

# 묶음 전체의 발급자·유효기간·주체를 모두 출력하려면 crl2pkcs7 파이프를 사용
#   -nocrl          CRL 없이 인증서 묶음만 PKCS#7 로 변환
#   -print_certs    PKCS#7 안의 모든 인증서 정보 출력
#   -text           각 인증서의 유효기간 등 상세 필드 출력
openssl crl2pkcs7 -nocrl -certfile fullchain.pem \
  | openssl pkcs7 -print_certs -text -noout \
  | grep -E 'Subject:|Issuer:|Not Before:|Not After :'
```

```bash
# 결과 (위 두 줄: x509 단독 / 아래 여덟 줄: crl2pkcs7 전체)
subject=CN=app.example.com
issuer=CN=Example Intermediate CA
        Issuer: CN=Example Intermediate CA
            Not Before: Dec 24 06:14:59 2026 GMT
            Not After : Dec 24 06:14:59 2027 GMT
        Subject: CN=app.example.com
        Issuer: CN=Example Root CA
            Not Before: Dec 24 06:14:59 2026 GMT
            Not After : Dec 23 06:14:59 2031 GMT
        Subject: CN=Example Intermediate CA
```

macOS 26.6.2 의 `bintrans(1)` 매뉴얼은 GNU 호환용 `-w` 도 받는다고 적습니다.[^macos-b64] 구버전 macOS 는 `-b 0` 만 받으므로, 이식 가능한 스크립트에는 `tr -d '\n'` 을 붙입니다.

`openssl x509` 만 돌리고 `fullchain.pem` 의 중간 CA 만료일까지 확인했다고 착각하기 쉽습니다. 묶음 파일은 `crl2pkcs7 -nocrl -certfile` 로 펼쳐 모든 장을 봐야 합니다.

### 실습 정리

「주의사항과 동작 원리」의 실습까지 모두 끝낸 뒤 실행합니다.

```bash
# 실습용 임시 디렉터리와 모든 테스트 키 삭제
cd / && rm -rf /tmp/openssl-sheet
```



## 관련 문서

> 이어서 볼 명령어 시트와 개념·운영 문서입니다.

- [SSL certificate chains·crt](../../proxy/01-04.SSL%20certificate%20chains%C2%B7crt.md) — RFC 8446 전송 순서와 Nginx·HAProxy 의 fullchain 배치 규칙
- [사설 Root CA·신뢰 저장소 배포](../../network/01-05.%EC%82%AC%EC%84%A4%20Root%20CA%C2%B7%EC%8B%A0%EB%A2%B0%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EB%B0%B0%ED%8F%AC.md) — OS·브라우저·컨테이너에 사설 Root CA 를 배포하는 경로
- [Ingress TLS와 Secret 갱신](../../../../08_cloud/docs/kubernetes/networking/01-01.Ingress%20TLS%C2%B7Secret%20%EA%B0%B1%EC%8B%A0.md) — `kubernetes.io/tls` Secret 구조와 무중단 교체 절차
- [JVM Truststore·Keystore·PKCS12](../../../../01_language/docs/jvm/02-01.JVM%20Truststore%C2%B7Keystore%C2%B7PKCS12.md) — JDK `keytool` 과 PKCS#12 신뢰 속성·`cacerts` 전면 대체 함정
- [date 참조 시트](../time/date.md) — `openssl x509 -enddate` 출력으로 만료까지 남은 일수를 계산하는 패턴



## 참고 자료

> 검증 환경과 근거 자료입니다.

- 검증 환경(Linux): OrbStack Ubuntu 26.04.1 LTS (arm64), `OpenSSL 3.5.5 27 Jan 2026`, `uutils coreutils 0.10.0`, Python `3.14.4`
- 검증 환경(macOS): macOS 26.6.2 `/usr/bin/base64` (`bintrans(1)`), `/usr/bin/openssl` (`LibreSSL 3.3.6`)
- 재검증 도구(macOS): Homebrew `openssl@3` (`OpenSSL 3.6.4`), Oracle GraalVM JDK `25+37.1`
- [openssl(1)](https://docs.openssl.org/3.5/man1/openssl/) · [openssl-req(1)](https://docs.openssl.org/3.5/man1/openssl-req/) · [openssl-x509(1)](https://docs.openssl.org/3.5/man1/openssl-x509/)
- [openssl-pkcs12(1)](https://docs.openssl.org/3.5/man1/openssl-pkcs12/) · [openssl-pkey(1)](https://docs.openssl.org/3.5/man1/openssl-pkey/) · [openssl-verify(1)](https://docs.openssl.org/3.5/man1/openssl-verify/)
- [openssl-s_client(1)](https://docs.openssl.org/3.5/man1/openssl-s_client/) · [openssl-s_server(1)](https://docs.openssl.org/3.5/man1/openssl-s_server/) · [openssl-verification-options(1)](https://docs.openssl.org/3.5/man1/openssl-verification-options/) · [X509_check_host(3)](https://docs.openssl.org/3.5/man3/X509_check_host/)
- [OSSL_PROVIDER-default(7)](https://docs.openssl.org/3.5/man7/OSSL_PROVIDER-default/) · [OSSL_PROVIDER-legacy(7)](https://docs.openssl.org/3.5/man7/OSSL_PROVIDER-legacy/) · [ingress-nginx TLS](https://kubernetes.github.io/ingress-nginx/user-guide/tls/)

[^env]: Ubuntu 26.04.1 `openssl version` 출력은 `OpenSSL 3.5.5 27 Jan 2026` 이며, macOS 26.6.2 `/usr/bin/openssl version` 출력은 `LibreSSL 3.3.6` 입니다 (2026-12-24 실측).
[^checkend]: `man openssl-x509` (OpenSSL 3.5.5): "Checks if the certificate expires within the next arg seconds and exits nonzero if yes it will expire or zero if not."
[^sclient-man]: `man openssl-s_client` (OpenSSL 3.5.5): `-verify_return_error` 는 검증 오류를 반환하며 보통 핸드셰이크를 fatal 오류로 중단합니다. `-servername` 이 없으면 `-connect` 의 DNS 이름 형식으로 SNI 를 자동 채웁니다(OpenSSL 1.1.1+).
[^copy-ext]: `man openssl-x509` (OpenSSL 3.5.5): "If arg is none or this option is not present then extensions are ignored. If arg is copy or copyall then all extensions are copied, except that subject identifier and authority key identifier extensions are not taken over when producing a certificate request."
[^ingress-tls]: [ingress-nginx TLS 문서](https://kubernetes.github.io/ingress-nginx/user-guide/tls/): "Ensure that the certificate order is leaf->intermediate->root".
[^noenc]: `man openssl-pkcs12` (OpenSSL 3.5.5): "The -nodes option was deprecated in OpenSSL 3.0, too; use -noenc instead."
[^sserver-chain]: `openssl s_server -cert fullchain.pem` 만 주면 리프 인증서 1장만 전송되어 `depth=0` 오류 `21` 이 발생하며, `-cert_chain inter-ca.crt` 를 함께 넘겼을 때 `0` 번·`1` 번 체인이 모두 전송되었습니다 (2026-12-24 실측).
[^cafile-default]: `man openssl-verification-options` (OpenSSL 3.5.5): "Many Linux distributions include a system default and configure OpenSSL to point to that." `-CAfile` 을 생략하면 배포판이 구성한 기본 신뢰 저장소를 씁니다.
[^java-cn]: [OpenJDK `HostnameChecker.java`](https://github.com/openjdk/jdk/blob/jdk-25%2B36/src/java.base/share/classes/sun/security/util/HostnameChecker.java) (`matchDNS`): `ALTNAME_DNS` SAN 이 없을 때만 `commonName` 으로 폴백합니다. `matchIP` 는 `iPAddress` SAN 만 검사합니다(JDK 25 실측).
[^verify-opt]: `man openssl-verification-options` (OpenSSL 3.5.5) 및 [`X509_check_host(3)`](https://docs.openssl.org/3.5/man3/X509_check_host/): "the default is to ignore the subject DN when at least one corresponding subject alternative names is present" / "the default is to use the subject DN when no corresponding subject alternative names are present."
[^legacy]: `man openssl-pkcs12` (OpenSSL 3.5.5) 및 [`OSSL_PROVIDER-default(7)`](https://docs.openssl.org/3.5/man7/OSSL_PROVIDER-default/)·[`OSSL_PROVIDER-legacy(7)`](https://docs.openssl.org/3.5/man7/OSSL_PROVIDER-legacy/): `-legacy` 없이는 legacy 프로바이더가 로드되지 않으며 기본 암호화는 `AES_256_CBC` 와 `PBKDF2` 입니다. 3DES 는 기본 프로바이더에 있고 RC2 는 legacy 프로바이더에 있습니다.
[^macos-b64]: macOS 26.6.2 `man base64` (`bintrans(1)`): "Options --wrap (or -w) and --ignore-garbage (or -i) are accepted for compatibility with GNU base64, but the latter is unimplemented and silently ignored."
