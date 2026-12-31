---
title: 08_cloud/docs/public-cloud — 클라우드 공급자 운영
tags: [moc, cloud, public-cloud, aws, gcp, finops, official-docs]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../k8s-keywords.md
  - ../../../02_os/network-keywords.md
  - ../karpenter/README.md
  - ../../book/networking-and-kubernetes/06-01.AWS%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%82%B9%EA%B3%BC%20EKS%20%E2%80%94%20VPC%20%EB%B6%80%ED%92%88%EC%9C%BC%EB%A1%9C%20%EC%A1%B0%EB%A6%BD%ED%95%98%EB%8A%94%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0.md
updated: 2026-12-31
---

# 클라우드 공급자 운영

---

> AWS·GCP·Azure 의 신원, 네트워크, 데이터·재해 복구, 비용, 관측·자동화를 공급자 공식 문서 기준으로 정리하는 자리입니다. 현재 01~04장 7편이 작성되어 있으며, 공급자별 폴더를 나누지 않고 공통 개념 축으로 관리합니다.

## 번호별 주제

> 문서 번호는 신원 기반에서 네트워크, 데이터·복구, 비용, 관측·자동화로 이어지는 읽기 순서입니다. 01~04장은 정본 7편과 후속 후보를 함께 묶고, 05장은 예정 자리입니다.

- **01 신원·권한·보안**: IAM 6단계 판정(RCP·SCP·Permission Boundary)과 역할·STS 를 [01-01](01-01.AWS%20IAM%20정책·역할·STS.md)에서 다룹니다. 후속 후보는 `AWS CloudTrail`, `AWS KMS·Secrets Manager`, `AWS GuardDuty·Security Hub·Inspector·Config` 입니다.
- **02 네트워크·보안 접속**: 멀티 VPC·TGW·PrivateLink·Direct Connect 는 [02-01](02-01.AWS%20VPC·Transit%20Gateway·PrivateLink.md)에서 다룹니다. GCP IAP·AWS SSM 터널과 폐쇄망 경유·비운영 비용 방어는 [02-02](02-02.GCP%20IAP·AWS%20SSM%20프록시%20터널%20접속.md)에 둡니다. ALB/NLB/GWLB·NAT 포트 고갈·Route 53 은 `02-03` 이후 후속 후보입니다.
- **03 데이터·저장소·재해 복구**: 4대 DR 등급과 RDS Multi-AZ·PITR·페일오버는 [03-01](03-01.AWS%20DR·Multi-Region·RDS%20PITR.md)에서 다룹니다. EBS 볼륨 유형·`st1` 버스트 크레딧·`EBS-optimized` 이중 병목·스트라이핑 내구성은 [03-02](03-02.AWS%20EBS%20볼륨%20유형·버스트·성능.md)에서 다룹니다. 후속 후보는 `AWS S3`, `AWS ElastiCache`, `GCP BigQuery·Cloud Composer` 입니다.
- **04 비용·FinOps**: AWS 태그·약정(SP/RI)·이그레스·스토리지 절감은 [04-01](04-01.AWS%20비용%20최적화·태깅.md)에서 다룹니다. OpenCost 배분과 파드 `requests` 적정화는 [04-02](04-02.K8s%20FinOps·OpenCost·Right-sizing.md)에서 이어 갑니다.
- **05 관측·운영 자동화 (예정)**: `AWS CloudWatch` 지표·로그·경보와 `AWS boto3 운영 자동화` 안전성을 다룰 예정 자리입니다.



## 폴더 경계

> 공급자 API·설정·과금 모델과 FinOps 만 이곳이 정본입니다. 일반 원리, 거버넌스, 쿠버네티스 내부 신원·노드 제어는 이웃 폴더가 맡습니다.

- 온프레미스·커널·일반 네트워크 원리는 [02_os/docs/network/](../../../02_os/docs/network/README.md)가 맡습니다.
- 단일 VPC·서브넷·보안 그룹·NACL 기초와 EKS 네트워킹 조립은 [networking-and-kubernetes/06-01](../../book/networking-and-kubernetes/06-01.AWS%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%82%B9%EA%B3%BC%20EKS%20%E2%80%94%20VPC%20%EB%B6%80%ED%92%88%EC%9C%BC%EB%A1%9C%20%EC%A1%B0%EB%A6%BD%ED%95%98%EB%8A%94%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0.md)이 맡습니다.
- SSO·SCIM·PAM·Bastion 일반 통제는 [02_os/docs/identity-access/](../../../02_os/docs/identity-access/README.md)가 맡습니다.
- 인증 심사 증적과 정기 권한 검토 기준은 [07_devops/docs/governance/](../../../07_devops/docs/governance/README.md)가 맡습니다.
- K8s 워크로드 신원(IRSA·Pod Identity)과 RBAC·감사 정책은 [../kubernetes/](../kubernetes/README.md)의 `security/` 묶음이 맡습니다.
- EKS 노드 프로비저닝과 Consolidation·Disruption 회수 운영은 [../karpenter/](../karpenter/README.md)가 맡습니다.



## 키워드 판정

> `*-keywords.md` 12개 중 관련 행이 있는 8개 전수 행에서 퍼블릭 클라우드·FinOps 및 경계 행 65건을 뽑아 분류했습니다. `GuardDuty·Security Hub·Inspector·Config` 와 `boto3` 는 아직 키워드 표에 행이 없는 기존 README 후보입니다.

| 키워드 행 (출처·단계) | 판정 | 근거 |
|---|---|---|
| EBS 볼륨 유형 — gp2·gp3·io2·Provisioned IOPS·Instance Store (`k8s` 4단계 L97 · 선택) | 이미 있음 | `03-02` (`gp2`→`gp3` 단가 비교는 `04-01` §4 보조) |
| 노드 오토스케일링 두 방식 — Cluster Autoscaler 와 Karpenter (`k8s` 4단계 L113 · 선택) | 다른 곳 정본 | `karpenter/01-01` |
| CA 가 AZ 를 고르지 못하는 이유 (`k8s` 4단계 L114 · 추천) | 다른 곳 정본 | `karpenter/01-01` |
| Karpenter NodePool·EC2NodeClass·weight·consolidation (`k8s` 4단계 L115 · 선택) | 다른 곳 정본 | `karpenter/01-01`·`01-02`; 노드 통합 절감 맥락은 `04-02` §4 보조 |
| overprovisioning — 낮은 PriorityClass 자리 표시 Pod (`k8s` 4단계 L116 · 선택) | 다른 곳 정본 | `karpenter/01-01` §3; 비용 트레이드오프는 `04-02` §4 보조 |
| 장애 도메인·가용 영역·리전·멀티 AZ·크로스/멀티 리전·지역 복제 (`k8s` 4단계 L118 · 선택) | 이미 있음 | `03-01` §1·§2 |
| 관리형 K8s 컨트롤 플레인 접근·사람 IAM↔RBAC·Public/Private (`k8s` 6단계 L163 · 추천) | 다른 곳 정본 | `kubernetes/security/01-03`; IAM 정책 평가는 `01-01` 연계 |
| Secret 관리·외부 저장소 — ESO·Vault·AWS Secrets Manager (`k8s` 6단계 L168 · 추천) | 후보 | 01장 `AWS KMS·Secrets Manager` 후보; 동기화는 `07_devops/docs/secrets/01-02` |
| 저장 암호화 — EncryptionConfiguration·KMS provider (`k8s` 6단계 L169 · 추천) | 후보 | 01장 `AWS KMS·Secrets Manager` 후보; K8s 연동은 `kubernetes-patterns/25-01` |
| EKS 워크로드 신원 — IRSA (`k8s` 6단계 L172 · 추천) | 다른 곳 정본 | `kubernetes/security/01-02` |
| EKS Pod Identity (`k8s` 6단계 L173 · 추천) | 다른 곳 정본 | `kubernetes/security/01-02` |
| EKS 봉투 암호화·제어부 로깅 (`k8s` 6단계 L174 · 선택) | 후보 | 01장 `AWS KMS·Secrets Manager`·05장 `AWS CloudWatch` 후보 |
| 감사 로그 — audit policy·로그 백엔드 (`k8s` 6단계 L177 · 추천) | 다른 곳 정본 | `kubernetes/security/05-01` |
| 시크릿 볼트·동적 시크릿·시크릿 로테이션 (`k8s` 6단계 L191 · 선택) | 다른 곳 정본 | `07_devops/docs/secrets/01-02`·`01-03` |
| 노드 회수를 막는 PDB·`maxSurge` (`k8s` 7단계 L213 · 추천) | 다른 곳 정본 | `karpenter/01-02` |
| 관리형 대 자체 운영 — EKS·GKE·AKS 선택 기준 (`k8s` 7단계 L221 · 추천) | 다른 곳 정본 | `kubernetes/operations/05-01` |
| 액티브-액티브·액티브-패시브·페일오버·페일백·리플리카 승격 (`k8s` 7단계 L228 · 선택) | 이미 있음 | `03-01` §2·§4 |
| 재해 복구·백업·스냅샷·PITR·RDS 자동 백업·복구 검증 (`k8s` 7단계 L230 · 선택) | 이미 있음 | `03-01` §2~§4 |
| 사용량 추적·빌링 미터링·사용량 기반 과금 (`k8s` 7단계 L234 · 선택) | 이미 있음 | `04-02` §2·§4 · `04-01` §2 |
| FinOps·리소스 태깅·코스트 할당·차지백·쇼백 (`k8s` 7단계 L235 · 선택) | 이미 있음 | `04-01` §1·§2 · `04-02` §4 |
| 이그레스 비용 (`k8s` 7단계 L236 · 선택) | 이미 있음 | `04-01` §4 · `04-02` §1 |
| VPC·서브넷·라우트 테이블·IGW·NAT GW (`network` 5단계 L215 · 필수) | 다른 곳 정본 | `book/networking-and-kubernetes/06-01` |
| Security Group·NACL — stateful·stateless (`network` 5단계 L216 · 필수) | 다른 곳 정본 | `book/networking-and-kubernetes/06-01` |
| IDS·IPS·DDoS 완화·AWS Shield 참조 (`network` 5단계 L218 · 추천) | 범위 밖 | 네트워크 보안 원리는 `02_os/book/cntd_computer-networking-top-down/08-05` |
| 클라우드 로드밸런서 — L4·L7 (`network` 5단계 L224 · 필수) | 후보 | 02장 ALB/NLB/GWLB 후보; 현행은 `book/networking-and-kubernetes/06-01` |
| 3사 기본값의 갈림 (`network` 5단계 L225 · 추천) | 범위 밖 | AWS·GCP·Azure 개관은 `book/networking-and-kubernetes/06-02` |
| 클라우드 관리형 DNS — Route 53 도메인 등록·레코드 (`network` 5단계 L226 · 추천) | 후보 | 02장 Route 53 후보; Resolver 양방향은 `02-01` §4 |
| VPN·사이트 간 연결·IPsec (`network` 5단계 L227 · 추천) | 다른 곳 정본 | `02_os/docs/identity-access/04-01`; AWS 이중화는 `02-01` §4 보조 |
| SSL VPN·Access Proxy — Teleport·Boundary·Rancher (`network` 5단계 L230 · 추천) | 다른 곳 정본 | `02_os/docs/identity-access/04-01`·`05-01`; 터널은 `02-02` 보조 |
| Bastion Host·점프 서버·개발망 겸용 횡적 이동 (`network` 5단계 L231 · 추천) | 다른 곳 정본 | `02_os/docs/identity-access/05-01`; IAP·SSM 대안은 `02-02` 보조 |
| AWS Direct Connect·전용선 (`network` 5단계 L233 · 추천) | 이미 있음 | `02-01` §4 |
| PrivateLink·VPC endpoint (`network` 5단계 L234 · 추천) | 이미 있음 | `02-01` §3 · `04-01` §4 |
| GSLB·DNS 로드밸런싱·failover (`network` 5단계 L241 · 추천) | 후보 | 02장 Route 53 라우팅 후보; ARC·DNS TTL 은 `03-01` §4 |
| VPC 피어링·Transit Gateway (`network` 5단계 L243 · 선택) | 이미 있음 | `02-01` §2 |
| LB 대상 유형 — instance·ip (`network` 5단계 L244 · 추천) | 후보 | 02장 ALB/NLB 후보 |
| NAT 게이트웨이 포트 고갈·`ErrorPortAllocation` (`network` 5단계 L245 · 추천) | 후보 | 02장 NAT 포트 고갈 후보 |
| 로드 밸런싱·NLB·GWLB·ELB·ALB (`network` 5단계 L246 · 선택) | 후보 | 02장 ALB/NLB/GWLB 후보; 현행은 `book/networking-and-kubernetes/06-01` |
| SCIM 과 계정 수명주기 (`network` 7단계 L304 · 선택) | 다른 곳 정본 | `02_os/docs/identity-access/` |
| KMS·키 관리 서비스·HSM·키 로테이션 (`network` 8단계 L366 · 선택) | 후보 | 01장 `AWS KMS·Secrets Manager` 후보; 일반 키 수명주기는 `07_devops/docs/secrets/01-03` |
| 멀티 계정 전략·랜딩 존·OU·SCP·퍼미션 바운더리 (`os` 5단계 L175 · 선택) | 이미 있음 | `01-01` §2; 랜딩 존·계정 벤딩은 `book/cicd_cicd-patterns/10-01` 보조 |
| 특권 접근 관리·JIT·세션 레코딩·DB 접근 제어 (`os` 5단계 L176 · 선택) | 다른 곳 정본 | `02_os/docs/identity-access/05-01`; 무포트 터널은 `02-02` 보조 |
| 불변 감사 로그·무결성·보존·아카이빙 (`os` 5단계 L177 · 선택) | 후보 | 01장 `AWS CloudTrail` 후보; 일반 수집·보존은 `06_observability/docs/audit/01-01` |
| IAM 사용자·역할·신뢰/권한/리소스 정책·STS AssumeRole (`os` 5단계 L179 · 선택) | 이미 있음 | `01-01` §1~§4 |
| 가용성·확장성·성능·비용 4축 트레이드오프 (`architecture` 1단계 L38 · 필수) | 다른 곳 정본 | `03_architecture/docs/tradeoff/01-01` |
| SLO·Error Budget·RTO·RPO 하한과 단위 경제 (`architecture` 1단계 L41 · 필수) | 다른 곳 정본 | `03_architecture/docs/tradeoff/01-01` · `06_observability/docs/foundations/01-03`; RTO·RPO 는 `03-01` §1, 단위 경제학은 `04-01` §2 보조 |
| 재해 복구 토폴로지 4종 (`architecture` 1단계 L42 · 추천) | 이미 있음 | `03-01` §2 |
| 클라우드 비용 최적화와 FinOps (`architecture` 1단계 L43 · 추천) | 이미 있음 | `04-01` §2~§4 · `04-02` §3 |
| 클라우드 책임 경계·IaaS·PaaS·SaaS·서버리스 (`architecture` 5단계 L119 · 추천) | 다른 곳 정본 | `03_architecture/book/bytebytego-system-design/06-01`; 점진 배포는 `07_devops/docs/gitops/01-01` |
| 클라우드와 셀프 호스팅 (`data` 1단계 L29 · 추천) | 다른 곳 정본 | `05_data/book/designing-data-intensive-applications/01-03` |
| 관리형 인메모리 캐시 — ElastiCache (`data` 1단계 L48 · 선택) | 후보 | 03장 `AWS ElastiCache` 후보 |
| 분산 FS 와 오브젝트 스토어·S3 호환 (`data` 9단계 L223 · 필수) | 후보 | 03장 `AWS S3` 후보; S3 클래스는 `04-01` §4 |
| MapReduce·Airflow(GCP Cloud Composer) (`data` 9단계 L224 · 추천) | 후보 | 03장 `GCP BigQuery·Cloud Composer` 후보 |
| 데이터 웨어하우스·데이터 레이크·BigQuery (`data` 9단계 L240 · 선택) | 후보 | 03장 `GCP BigQuery·Cloud Composer` 후보 |
| Loki 와 LogQL·오브젝트 스토리지 백엔드(S3/MinIO) (`observability` 4단계 L80 · 필수) | 다른 곳 정본 | `06_observability/docs/lgtm/02-01` |
| 인프라 관측 — K8s 수집기와 클라우드 3사 (`observability` 7단계 L143 · 추천) | 다른 곳 정본 | `06_observability/book/observability_with_grafana/07-01` |
| 클라우드 기본 모니터링 — AWS CloudWatch (`observability` 7단계 L144 · 선택) | 후보 | 05장 `AWS CloudWatch` 후보 |
| 클라우드 네이티브 레지스트리 — Harbor·AWS ECR (`devops` 3단계 L91 · 추천) | 다른 곳 정본 | `07_devops/docs/artifact/registry/01-01`·`01-03` |
| 플랫폼 API 로 인프라 요청 — XR·RDS 셀프서비스 (`devops` 7단계 L183 · 추천) | 다른 곳 정본 | `07_devops/docs/iac/03-01` |
| CI 의 클라우드 접근 — OIDC·IAM Role Trust Policy (`devops` 8단계 L197 · 필수) | 이미 있음 | `01-01` §3·§4; CI 통합은 `07_devops/docs/secrets/01-01` |
| GitOps 시크릿 관리 패턴과 암호화 키 수명주기 (`devops` 8단계 L205 · 추천) | 다른 곳 정본 | `07_devops/docs/secrets/01-02`·`01-03` |
| 변경 영향 분석 — PR diff(IAM/RBAC 등) (`devops` 8단계 L227 · 선택) | 다른 곳 정본 | `07_devops/docs/governance/` |
| 접근 권한 정기 검토 (`devops` 10단계 L268 · 추천) | 다른 곳 정본 | `07_devops/docs/governance/접근 권한 정기 검토.md` |
| 망분리·망연계 (`devops` 10단계 L270 · 추천) | 다른 곳 정본 | `02_os/docs/proxy/02-03` · `02_os/docs/identity-access/05-01` |
| 멀티 노드풀과 Spot VM (`ai` 6단계 L121 · 추천) | 이미 있음·다른 곳 정본 | Spot VM 은 `02-02` §4·`04-01` §3 이미 있음, 멀티 노드풀은 `../karpenter/01-01` 다른 곳 정본(`07_devops/book/aic_ai-infra-claude/07-01` 보조) |
| GPU 워크로드 확장 — KEDA·HPA·Karpenter (`ai` 9단계 L183 · 추천) | 다른 곳 정본 | `keda/01-01` · `karpenter/01-01` |



## 관련 문서

- [08_cloud/docs MOC](../README.md) — 제품별 폴더 규칙과 전체 문서 목록
- [08_cloud MOC](../../README.md) — 대분류 지도와 경계 기준
- [k8s-keywords.md](../../k8s-keywords.md) — Kubernetes·FinOps·DR 키워드 연결표
- [network-keywords.md](../../../02_os/network-keywords.md) — 클라우드 네트워크·보안 접속 키워드 연결표
- [karpenter/](../karpenter/README.md) — EKS 노드 프로비저닝과 Consolidation·PDB 운영
