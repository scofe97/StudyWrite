---
title: Kustomize
tags: [kubernetes, kustomize, overlays, base, kubectl]
status: final
source:
  - https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/
  - https://kubectl.docs.kubernetes.io/references/kustomize/
  - https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/labels/
  - https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/commonlabels/
  - https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/images/
  - https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/generatoroptions/
  - https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/configmapgenerator/
  - https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/sortoptions/
  - https://fluxcd.io/flux/components/helm/helmreleases/
updated: 2027-01-01
---

# Kustomize

---

> Kustomize 는 템플릿 없이 순수 YAML 위에서 환경별 차이를 조합하는 도구입니다. Helm 이 패키지와 버전 관리에 강하다면, Kustomize 는 같은 매니페스트를 dev·staging·prod 로 안전하게 변형하는 데 강합니다.

## 학습 목표

> Helm 과 Kustomize 를 경쟁 도구가 아니라 다른 계층의 도구로 구분합니다.

이 장을 끝내면 다음에 답할 수 있습니다.

1. Kustomize 가 템플릿 없이 오브젝트를 조합하는 방식을 설명할 수 있습니다.
2. `base` 와 `overlay` 구조로 환경별 차이를 어떻게 관리하는지 설명할 수 있습니다.
3. `kubectl apply -k` 와 `kubectl kustomize` 미리보기 흐름을 설명할 수 있습니다.
4. generator 의 장점과 해시 주의점, Helm·ArgoCD 와의 조합을 설명할 수 있습니다.



## 사전 지식

> 이 장은 다음을 안다고 가정합니다.

1. Deployment·Service 매니페스트를 직접 작성·`apply` 해 본 경험이 있습니다.
2. [Helm values와 렌더 검증](../helm/01-03.Helm%20values%EC%99%80%20%EB%A0%8C%EB%8D%94%20%EA%B2%80%EC%A6%9D.md)의 템플릿·values 개념을 이해합니다.
3. dev/prod 처럼 환경별로 설정이 달라지는 상황을 겪어 봤습니다.



## 1. 왜 Kustomize인가

> 값 치환보다 "원본 유지 + 차이만 선언" 이 중요할 때 Kustomize 가 빛납니다.

Helm 은 강력하지만 템플릿 로직이 복잡해질수록 차트 읽기가 어려워집니다. 반대로 Kustomize 는 원본 매니페스트를 그대로 두고 이름 접두사·레이블·이미지 태그·패치만 덧씌웁니다. 그래서 "같은 앱을 dev 와 prod 에 배포하되 replica 수와 도메인만 다르다" 같은 문제에 특히 잘 맞습니다.

공식 문서 기준으로 Kustomize 는 `kubectl` 에 내장돼 있어 추가 설치 없이 `kubectl apply -k` 로 쓸 수 있습니다. CI/CD 와 GitOps 에서 별도 렌더링 서버 없이 바로 적용할 수 있다는 뜻입니다.



## 2. base와 overlay

> 환경마다 매니페스트를 통째로 복사하면 공통 변경을 빠뜨리기 쉽습니다. Kustomize 는 원본과 환경별 차이를 분리해 이 문제를 풉니다.

```bash
my-app/
├── base/
│   ├── deployment.yaml
│   ├── service.yaml
│   └── kustomization.yaml
└── overlays/
    ├── dev/
    │   └── kustomization.yaml
    └── prod/
        └── kustomization.yaml
```

![base 매니페스트에 환경별 overlay 를 씌워 배포하는 흐름](_assets/Kustomize.base-overlay.svg)

`base` 는 공통 원본이고 `overlay` 는 환경별 차이입니다. 예를 들어 `prod` overlay 는 replica 수를 늘립니다. 리소스 제한을 강화하거나 Ingress 호스트를 교체할 수도 있습니다.

```yaml
# overlays/prod/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../../base

images:
  - name: my-app
    newTag: "1.2.3"

replicas:
  - name: my-app
    count: 3

# v5.0.0+ 권장: 불변 selector 충돌을 피하려면 includeSelectors: false 를 유지합니다
labels:
  - pairs:
      env: prod
    includeSelectors: false
    includeTemplates: true
```

위 예제의 `labels` 블록은 Kustomize v5.0.0 이상에서 `commonLabels` 대신 쓰는 공식 방식입니다.[^kust-labels]



## 3. 자주 쓰는 기능

> 공통 라벨이나 이미지 태그를 수동으로 고치면 불변 필드 충돌이나 오치환이 생깁니다. Kustomize 는 이 변경을 선언적 필드로 분리해 안전하게 조합합니다.

| 기능 | 용도 |
|------|------|
| `resources` | 다른 YAML 이나 base 포함 |
| `images` | 이미지 이름·태그·다이제스트 치환 |
| `patches` | 특정 필드만 덮어쓰기 |
| `labels` | 공통 라벨 주입(`commonLabels` 는 v5.0.0 폐기 예정) |
| `commonAnnotations` | 공통 어노테이션 주입 |
| `configMapGenerator` | 외부 파일이나 리터럴에서 ConfigMap 생성 |
| `secretGenerator` | 외부 파일이나 리터럴에서 Secret 생성 |
| `sortOptions` | 최상위 빌드 결과의 리소스 정렬 방식 지정 |

```yaml
configMapGenerator:
  - name: my-app-config
    files:
      - application.properties
```

generator 는 기본적으로 이름 끝에 내용 해시를 붙입니다. 설정 파일이 바뀌면 ConfigMap 이름이 달라져 Pod 롤링 재기동을 유도합니다. 반면 외부 CR 이 고정 이름을 참조하는 구조에서는 해시 때문에 연결이 끊어질 수 있습니다.

### 공통 라벨과 불변 selector 보호

`commonLabels` 는 Kustomize v5.0.0 에서 폐기 예정(deprecated)으로 지정됐습니다.[^kust-commonlabels] `kustomize.config.k8s.io/v1beta1` API 에는 남지만 예정된 `v1` API 에서는 제외됩니다. 기존 파일은 `kustomize edit fix` 명령으로 `labels` 형식으로 자동 변환할 수 있습니다.

`commonLabels` 가 운영 장애를 부르는 이유는 주입 범위가 넓기 때문입니다.
이 필드는 세 자리를 한꺼번에 바꿉니다.

- `metadata.labels`: 리소스 자체의 라벨
- `spec.template.metadata.labels`: Pod 템플릿의 라벨
- `spec.selector.matchLabels`: 관리할 Pod 를 고르는 선택자

Kubernetes 에서 Deployment 의 `spec.selector` 는 불변(immutable) 필드입니다.[^k8s-deploy] StatefulSet·DaemonSet 도 마찬가지로 한 번 생성되면 수정할 수 없습니다. 반면 Service 의 `spec.selector` 는 불변 필드가 아닙니다. 다만 셀렉터를 바꾸면 기존 Pod 엔드포인트 매칭이 끊길 수 있습니다. Kustomize 공식 문서도 Deployment·Service 같은 리소스의 selector 를 적용 뒤 바꾸지 말라고 권고합니다.[^kust-labels]

이미 배포된 워크로드에 새 `commonLabels` 를 적용하면 오류가 납니다. 오류 메시지에는 `spec.selector` 와 `field is immutable` 이 함께 찍힙니다.

`kubectl` v1.37.2(내장 Kustomize v5.8.1)로 `commonLabels` 를 렌더링하면 아래 경고가 함께 출력됩니다.

```bash
# 결과 (실측 · kubectl v1.37.2 / Kustomize v5.8.1)
# Warning: 'commonLabels' is deprecated. Please use 'labels' instead. Run 'kustomize edit fix' to update your Kustomization automatically.
```

Kustomize 공식 `labels` 변환기는 주입 범위를 세 불리언 옵션으로 나눕니다.[^kust-labels] 세 옵션의 기본값은 모두 `false` 입니다.

| 설정 | 리소스 라벨 | 선택자(`spec.selector`) | Pod 템플릿 라벨 | 운영 적용 안전성 |
|---|---|---|---|---|
| `commonLabels` (폐기 예정) | 추가 | 추가 | 추가 | 기존 워크로드 변경 시 실패 |
| `labels` (`includeSelectors: false`) | 추가 | 미변경 | 미변경 | 안전(기본값) |
| `labels` (`includeTemplates: true`) | 추가 | 미변경 | 추가 | 안전(Pod 라벨만 반영) |
| `labels` (`includeSelectors: true`) | 추가 | 추가 | 추가 | `commonLabels` 와 동일하게 충돌 위험 |
| `labels` (`includeVolumeClaimTemplates: true`) | 추가 | 미변경 | 미변경 | 안전(StatefulSet PVC 템플릿 반영) |

`includeSelectors: true` 를 기존 리소스에 켜면 `commonLabels` 와 같은 충돌이 일어납니다. 이미 배포된 Deployment 에 `env: prod` 를 추가할 때를 보겠습니다. 이때는 `includeSelectors: false` 와 `includeTemplates: true` 를 함께 씁니다.

같은 `base` Deployment(`app: my-app` selector 보유)에 위 조합을 적용한 실측 결과는 다음과 같습니다. `spec.selector.matchLabels` 는 그대로 남고 메타데이터와 Pod 템플릿에만 `env: prod` 가 들어갑니다.

```yaml
# 결과 (실측 · kubectl kustomize v5.8.1)
apiVersion: apps/v1
kind: Deployment
metadata:
  labels:
    env: prod
  name: my-app
spec:
  replicas: 1
  selector:
    matchLabels:
      app: my-app
  template:
    metadata:
      labels:
        app: my-app
        env: prod
```

### 이미지 태그 안전 갱신

CI/CD 파이프라인에서 `sed` 정규식으로 이미지 태그를 치환하면 무관한 필드까지 바뀌거나 YAML 들여쓰기가 깨지기 쉽습니다. Kustomize 는 `kustomization.yaml` 의 `images` 필드만 구조적으로 갱신합니다.[^kust-images]

명령 실행 주체에 주의해야 합니다. `kubectl` 은 렌더링과 적용(`kubectl kustomize`, `kubectl apply -k`)만 내장합니다. `kustomize edit set image` 는 별도 설치하는 독립 `kustomize` CLI 하위 명령입니다. 아래 예제는 공식 소스(`setimage.go`)를 대조해 작성했습니다. 로컬 환경에 독립 바이너리가 없어 직접 실행하지는 않았습니다.[^kust-setimage]

```bash
# overlay 디렉터리로 이동(이 폴더의 kustomization.yaml 을 갱신합니다)
cd overlays/prod

# 이름과 레지스트리가 같고 태그만 바꿀 때
kustomize edit set image my-app=my-app:1.2.3

# 레지스트리와 이름을 바꾸고 다이제스트로 고정할 때
kustomize edit set image my-app=registry.example/my-app@sha256:<DIGEST>

# 갱신 결과를 클러스터 적용 전에 미리 확인
kubectl kustomize .
```

위 명령을 실행하면 `kustomization.yaml` 에 아래 `images` 항목이 추가되거나 기존 항목이 덮어써집니다.

```yaml
# kustomization.yaml (kustomize edit set image 결과 예시)
images:
  - name: my-app
    newName: registry.example/my-app
    digest: sha256:<DIGEST>
```

태그에는 영문, 숫자, `.`, `_`, `-` 만 쓸 수 있습니다.[^kust-setimage] 이름이나 태그나 다이제스트 자리에 `*` 를 넣으면 기존 `kustomization.yaml` 에 적힌 값을 유지합니다.

조용한 실패 지점이 둘 있습니다. 잘못된 디렉터리에서 실행하면 엉뚱한 overlay 의 `kustomization.yaml` 이 갱신됩니다. `name` 값이 원본 이미지 이름과 달라도 오류가 나지 않습니다. 변경 반영 여부는 `kubectl kustomize` 출력으로 확인해야 합니다.

### 해시 비활성화와 HelmRelease 연동

앞선 `configMapGenerator` 예제를 Kustomize v5.8.1 로 렌더링해 보겠습니다. 이름 뒤에 내용 해시가 붙어 `my-app-config-gk9h2m7g7d` 가 됩니다. Deployment 가 볼륨이나 `envFrom` 으로 참조하면 Kustomize 가 해시 이름까지 자동으로 바꿉니다. 그래서 설정이 바뀔 때마다 새 ConfigMap 이 생기고 Pod 롤링 재기동이 일어납니다.

반면 Flux 의 `HelmRelease.spec.valuesFrom` 같은 커스텀 리소스(CR)는 기본 참조 치환 대상이 아닙니다. `valuesFrom` 은 같은 namespace 안의 ConfigMap 이나 Secret 을 `metadata.name` 으로 참조합니다.[^flux-hr] `valuesKey` 기본값은 `values.yaml` 이고 `optional` 기본값은 `false` 입니다. 해시를 그대로 두면 별도 설정 없이는 `HelmRelease` 가 새 ConfigMap 을 찾지 못합니다.

이름을 고정하는 설정은 `disableNameSuffixHash: true` 입니다. 선언 위치에 따라 적용 범위가 다릅니다.[^kust-genopt]

- 전역 설정(`generatorOptions`): 해당 파일의 모든 generator 해시를 끕니다.
- 개별 설정(`configMapGenerator[].options`): 지정한 ConfigMap 하나의 해시만 끕니다.

전역 설정에는 병합 함정이 있습니다. 전역 `generatorOptions` 에서 `disableNameSuffixHash: true` 를 켜면 되돌릴 수 없습니다. 불리언 병합 방식 때문에 개별 generator 에서 해시를 다시 켤 수 없기 때문입니다.[^kust-cmgen] `HelmRelease` 용 values ConfigMap 만 고정할 때는 개별 `options` 에 적는 편이 안전합니다.

출력 순서를 제어할 때는 Kustomize v5.0.0 에 도입된 `sortOptions` 를 씁니다.[^kust-sort] 폐기 예정인 `--reorder` CLI 플래그를 대체합니다. 단, 최상위 `kustomization.yaml` 에서만 적용됩니다. `resources` 로 불러온 base 안의 선언은 무시됩니다.

아래 표는 `sortOptions` 의 정렬 기준(`order` 필드)별 출력 순서를 비교합니다.

| 정렬 방식 | 규칙 | `hr.yaml` + `configMapGenerator` 출력 순서 (v5.8.1 실측) |
|---|---|---|
| `legacy` (기본값) | `orderFirst` 목록 우선 정렬(`ConfigMap` 포함) | `ConfigMap` 먼저, `HelmRelease` 나중 |
| `fifo` | 선언·적재 순서를 바꾸지 않고 유지 | `HelmRelease` 먼저, 생성된 `ConfigMap` 나중 |

`fifo` 는 다중 ConfigMap 이나 diff 순서를 고정할 때 유용합니다. 다만 위 실측에서는 `resources` 에 있는 `HelmRelease` 가 생성된 `ConfigMap` 보다 먼저 출력됩니다. `fifo` 만으로는 클러스터 생성 순서를 보장할 수 없습니다. Argo CD 환경이라면 `argocd.argoproj.io/sync-wave` 같은 어노테이션으로 적용 순서를 따로 선언합니다.

아래 설정은 개별 generator 에서만 해시를 끄고 Flux 즉시 감지 라벨을 붙이며 `fifo` 정렬을 적용한 예입니다. `kubectl kustomize`(v5.8.1)로 렌더링을 확인했습니다.

```yaml
# kustomization.yaml (개별 해시 비활성화 + Flux watch 라벨)
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
sortOptions:
  order: fifo
resources:
  - helmrelease.yaml
configMapGenerator:
  - name: my-app-values
    options:
      disableNameSuffixHash: true
      labels:
        reconcile.fluxcd.io/watch: Enabled
    files:
      - values.yaml
```

해시를 끄면 자동 갱신 트레이드오프가 따라옵니다.

- Deployment Pod 재기동: 이름이 같아 Pod 템플릿이 바뀌지 않으므로 롤링 재기동이 자동으로 일어나지 않습니다. `subPath` 없이 마운트한 볼륨 파일은 kubelet 동기로 갱신됩니다. 반면 환경변수(`env`, `envFrom`)와 `subPath` 마운트는 컨테이너 재시작이나 별도 reloader 없이는 갱신되지 않습니다.[^k8s-cm]
- Flux `HelmRelease` 재조정: ConfigMap 데이터만 바뀌면 `HelmRelease.metadata.generation` 이 변하지 않습니다. `.spec.interval` 전에 즉시 업그레이드하려면 감시 설정이 필요합니다. 참조 ConfigMap 에 `reconcile.fluxcd.io/watch: Enabled` 라벨을 붙입니다. 또는 `helm-controller` 에 `--watch-configs-label-selector=owner!=helm` 플래그를 줍니다.[^flux-hr] 감시 대상은 `optional: true` 여도 삭제를 포함한 이벤트가 업그레이드를 유발합니다.
- 해시 유지 대안: `configurations` 파일에 `nameReference` 를 등록할 수 있습니다. `HelmRelease` 의 `spec/valuesFrom/name` 을 가리키게 두면 이름 해시와 참조가 함께 갱신됩니다.



## 4. Helm과의 관계

> Helm 과 Kustomize 는 대체재보다 조합 대상에 가깝습니다.

Helm 은 외부 애플리케이션을 패키지 단위로 설치하고 버전 이력을 관리하는 데 강합니다. Kustomize 는 이미 존재하는 YAML 을 환경별로 조정하는 데 강합니다. 실무에서는 두 패턴이 같이 쓰입니다.

![Helm 과 Kustomize 의 역할 분리 및 Argo CD 연동](_assets/Kustomize.helm-kustomize-argo.svg)

- 외부 오픈소스 설치: Helm
- 우리 팀 앱의 환경별 배포 차이: Kustomize
- Git 상태를 계속 클러스터에 맞추기: ArgoCD

ArgoCD 는 Helm 소스와 Kustomize 소스를 모두 지원합니다. 그래서 "공용 플랫폼은 Helm, 애플리케이션 오버레이는 Kustomize" 같은 구조가 자연스럽습니다.

### Helm post-renderer 결합

서드파티 Helm 차트가 `values.yaml` 로 노출하지 않은 필드를 고쳐야 할 때가 있습니다. 조직 공통 어노테이션이나 사이드카 볼륨, 보안 컨텍스트 패치가 대표적입니다. 차트를 포크(fork)해 직접 수정하면 업스트림 버전이 올라갈 때마다 병합 부담이 쌓입니다.

**post-renderer** 는 차트를 포크하지 않고 렌더링 직후 단계에 Kustomize 패치를 덧씌우는 방식입니다. Helm 이 차트 템플릿을 YAML 로 렌더링해 표준 입력(`stdin`)으로 넘깁니다. post-renderer 는 Kustomize 패치를 씌운 결과를 표준 출력(`stdout`)으로 돌려줍니다. Helm 은 이 최종 매니페스트를 출력하거나 클러스터에 적용합니다.

| 구분 | Helm 3 | Helm 4 (v4.1.4 실측) |
|---|---|---|
| `--post-renderer` 인자 | 임의 실행 스크립트 경로 (`./kustomize.sh`) | `postrenderer/v1` 타입 플러그인 이름 |
| 스크립트 경로 직접 전달 | 동작함 | `plugin: {Name:... Type:postrenderer/v1} not found` 오류로 실패 |
| 플러그인 없이 로컬 결합 | `helm template > all.yaml && kubectl kustomize` | 동일하게 2단계 파이프라인으로 우회 가능 |

Helm v4.1.4 와 `kubectl` v1.33.9(내장 Kustomize v5.6.0)로 직접 실측했습니다. 어노테이션과 보안 컨텍스트 항목이 없는 최소 차트(`demo-chart`)를 사용했습니다. 먼저 `overlay/kustomization.yaml` 에 공통 어노테이션과 JSON 패치를 선언합니다.

```yaml
# overlay/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - all.yaml
commonAnnotations:
  company.example/owner: platform-team
patches:
  - target:
      kind: Deployment
      name: demo-web
    patch: |-
      - op: add
        path: /spec/template/spec/securityContext
        value:
          runAsNonRoot: true
```

Helm 4 에서 `--post-renderer` 로 이 패치를 붙이려면 `postrenderer/v1` 플러그인을 등록해야 합니다. 실행 스크립트는 `stdin` 을 `all.yaml` 에 저장한 뒤 `kubectl kustomize` 를 호출합니다.

```bash
#!/usr/bin/env bash
# overlay/kustomize.sh (chmod +x 필요)
set -euo pipefail
cat <&0 > ./overlay/all.yaml
kubectl kustomize ./overlay
```

```yaml
# plugins/kustpost/plugin.yaml
apiVersion: v1
type: postrenderer/v1
name: kustpost
version: 0.1.0
runtime: subprocess
runtimeConfig:
  protocolVersion: v1
  platformCommand:
    - command: ./overlay/kustomize.sh
```

```bash
# 1) Helm 4 에서 스크립트 경로를 직접 넘기면 postrenderer/v1 플러그인을 찾지 못해 실패합니다
helm template demo ./demo-chart --post-renderer ./overlay/kustomize.sh
# Error: invalid argument "./overlay/kustomize.sh" for "--post-renderer" flag:
#   plugin: {Name:./overlay/kustomize.sh Type:postrenderer/v1} not found

# 2) postrenderer/v1 플러그인으로 등록해 호출합니다
HELM_PLUGINS=./plugins helm template demo ./demo-chart --post-renderer kustpost

# 3) 플러그인 등록 없이 로컬 렌더·CI 파이프라인에서만 패치할 때는 2단계로 잇습니다
helm template demo ./demo-chart > ./overlay/all.yaml
kubectl kustomize ./overlay
```

2번과 3번 명령 모두 같은 Deployment YAML 을 출력합니다. 차트 원본에 없던 어노테이션과 `runAsNonRoot: true` 가 덧씌워졌습니다.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  annotations:
    company.example/owner: platform-team
  name: demo-web
spec:
  replicas: 1
  selector:
    matchLabels:
      app: demo-web
  template:
    metadata:
      annotations:
        company.example/owner: platform-team
      labels:
        app: demo-web
    spec:
      containers:
      - image: nginx:1.27
        name: web
      securityContext:
        runAsNonRoot: true
```

여러 릴리스에 이 후처리를 선언적으로 묶어 관리하는 방법은 [Helmfile](../helm/03-04.Helmfile.md#postrenderer-로-차트-후처리)에서 다룹니다.



## 5. 실습 기록

> 개인 GCP K8s 클러스터에서 base/overlay 를 만들어 dev·prod 차이를 확인합니다.

### 실습 1: 렌더링 미리보기 후 적용

```bash
# 항상 먼저 렌더링 결과를 본다 (템플릿이 없어도 실수는 생긴다)
kubectl kustomize overlays/dev

# 결과의 이름·라벨·이미지 태그를 확인한 뒤 적용
kubectl apply -k overlays/dev
```

**예상 결과(미리보기 일부):**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  labels:
    env: dev
  name: my-app
spec:
  replicas: 1
  ...
```

`kubectl kustomize` 로 먼저 렌더링하면 overlay 가 base 에 합쳐진 결과를 눈으로 확인합니다. 라벨 주입, 이미지 태그, replica 수의 오타를 적용 전에 거를 수 있습니다. dev 와 prod 를 각각 렌더해 차이를 대조해 보는 것이 overlay 학습의 핵심입니다.



## 6. 면접 대비 요약

> 핵심 정의와 자주 나오는 질문 포인트를 한 번에 되짚습니다.

### 한 줄 정의

Kustomize 는 템플릿 없이 base 원본에 overlay 로 환경별 차이만 덧씌우는 `kubectl` 내장 도구로, Helm 의 패키지 관리와 역할이 다릅니다.

### 핵심 포인트 3가지

1. base(공통)와 overlay(환경 차이) 구조로 원본을 보존한 채 차이만 선언합니다.
2. `kubectl apply -k` 로 추가 도구 없이 적용하고 `kubectl kustomize` 로 미리보기합니다.
3. Helm 은 패키지 설치, Kustomize 는 환경 오버레이, ArgoCD 는 동기화로 역할이 갈립니다.

### 자주 묻는 포인트

- Helm 과 Kustomize 선택: 대체재가 아니라 조합입니다. 외부 오픈소스는 Helm, 우리 팀 앱 환경 차이는 Kustomize 를 씁니다.
- `commonLabels` 대체: v5.0.0 에서 폐기 예정이며 `labels` 와 `includeSelectors: false` 를 써야 불변 selector 충돌을 피합니다.
- `configMapGenerator` 이름 해시: 기본 해시는 Pod 롤링 재기동을 유도합니다. 외부 CR 고정 참조 시에는 개별 `options.disableNameSuffixHash: true` 와 감시 라벨 여부를 함께 정합니다.
- 적용 전 확인 명령: `kubectl kustomize` 로 이름, 라벨, 이미지 태그를 먼저 확인합니다.



## 7. 점검 질문

> Kustomize 를 환경별 구성 조합 도구로 이해했는지 자답으로 점검합니다.

### Q1. base와 overlay의 분리 경계

`base` 와 `overlay` 를 어디까지 나눠야 합니까?

dev 와 prod 가 너무 달라져 overlay 가 새 매니페스트 수준이 되면 어떻게 합니까?

### Q2. patch 전략 선택

strategic merge patch 와 JSON patch 는 어떤 기준으로 고릅니까?

patch 가 적용되지 않는 것처럼 보이면 무엇부터 확인합니까?

### Q3. generator 해시 비활성화 조건

`HelmRelease.spec.valuesFrom` 이 `configMapGenerator` 결과를 참조할 때 해시를 끌지 유지할지 어떻게 정합니까?

전역 `generatorOptions` 대신 개별 `options` 에 해시 비활성화를 적는 이유는 무엇입니까?

### Q4. Helm과 Kustomize 역할 분리

Helm 과 Kustomize 를 함께 쓸 때 충돌을 피하려면 역할을 어떻게 나눕니까?

### Q5. 미리보기와 적용 명령 차이

`kubectl kustomize` 와 `kubectl apply -k` 는 운영 흐름에서 어떤 차이가 있습니까?

### Q6. commonLabels 적용 실패 원인

운영 중인 Deployment 에 `commonLabels` 로 `env: prod` 를 추가했다가 적용이 실패했습니다.

원인과 공식 대안, 그리고 `sortOptions: order: fifo` 만 믿을 때 놓치는 함정은 무엇입니까?



## 정답 (자답 후 펼치기)

> 위 질문 6개에 먼저 자답한 뒤 아래를 읽으세요.

### 정답 1 — base와 overlay 경계

`base` 는 환경에 상관없이 유지되는 원본 매니페스트입니다. `overlay` 는 replica 수, 도메인, 리소스 요청값, 이미지 태그 같은 환경별 차이만 가집니다.

dev 와 prod 가 지나치게 달라지면 `base` 를 더 작은 단위로 쪼개거나 앱 구조를 나눕니다. Kustomize 는 차이를 관리하는 도구이지 서로 다른 두 시스템을 합치는 도구가 아니기 때문입니다.

### 정답 2 — patch 전략 선택

일반적인 Deployment 필드 수정은 strategic merge patch 가 읽기 쉽습니다. 리스트 항목을 정확히 교체하거나 삭제할 때는 JSON patch 가 명확합니다.

patch 가 안 먹는 것처럼 보이면 대상의 `kind`, `name`, `namespace` 를 먼저 확인합니다. 그다음 `kubectl kustomize` 출력으로 병합 결과를 검증합니다.

### 정답 3 — 해시 유지와 비활성화 판단

`HelmRelease` 는 CRD 라 Kustomize 가 기본적으로 `spec.valuesFrom[].name` 을 해시 이름으로 바꾸지 못합니다. 고정 이름이 필요하면 해시를 끄고, 해시를 유지할 때는 `configurations` 에 `nameReference` 를 등록합니다.

전역 `generatorOptions` 에서 `disableNameSuffixHash: true` 를 켜면 개별 generator 에서 해시를 다시 켤 수 없습니다. 그래서 개별 `options` 에 설정합니다.

해시를 끄면 Pod 롤링 재기동이나 `HelmRelease` 즉시 재조정이 자동 발동하지 않습니다. `reconcile.fluxcd.io/watch: Enabled` 라벨이나 reloader 전략을 함께 결정해야 합니다.

### 정답 4 — Helm과 Kustomize 역할

외부 플랫폼과 오픈소스 설치는 Helm 에 맡깁니다. 우리 팀 앱의 환경별 차이는 Kustomize, Git 상태 동기화는 ArgoCD 로 나눕니다. 한 도구가 모든 문제를 풀려 하면 템플릿이나 패치 계층이 과도하게 복잡해지기 때문입니다.

### 정답 5 — 렌더 미리보기와 적용 분리

`kubectl kustomize` 는 합성 YAML 을 표준 출력으로 보여 주기만 하며 클러스터를 건드리지 않습니다. 그래서 PR 리뷰와 CI diff 에 씁니다.

`kubectl apply -k` 는 같은 결과를 클러스터에 즉시 반영합니다. prod overlay 를 잘못 고르면 바로 장애가 나므로 미리보기 뒤 적용하는 두 단계가 안전합니다. ArgoCD 를 쓰는 환경이라면 `apply -k` 를 거의 쓰지 않고 Git push 가 적용 트리거가 됩니다.

### 정답 6 — commonLabels 충돌 방지

`commonLabels` 는 Kustomize v5.0.0 에서 폐기 예정인 필드입니다. 이 필드는 `spec.selector.matchLabels` 까지 바꾸므로 이미 배포된 Deployment 에서 불변 필드 오류로 실패합니다.

공식 `labels` 필드로 옮기고 `includeSelectors: false` 와 `includeTemplates: true` 를 함께 지정합니다. 그래야 선택자를 지키면서 Pod 템플릿에 라벨을 넣을 수 있습니다.

`sortOptions: order: fifo` 는 최상위 `kustomization.yaml` 에서만 동작합니다. `resources` 의 `HelmRelease` 와 `configMapGenerator` 를 함께 쓰면 `HelmRelease` 가 먼저 출력됩니다. 그래서 클러스터 생성 순서는 별도 수단으로 보장해야 합니다.



## 관련 문서

> Helm 다음 단계와 GitOps 연결 지점을 함께 봅니다.

- [Helm 차트 작성](../helm/02-01.Helm%20%EC%B0%A8%ED%8A%B8%20%EC%9E%91%EC%84%B1.md) — 템플릿 설계와 차트 작성
- [Application 관리하기 — 소스·대상·Helm·Kustomize 와 삭제·finalizer](../../book/argocd-up-and-running/04-01.Application%20%EA%B4%80%EB%A6%AC%ED%95%98%EA%B8%B0%20%E2%80%94%20%EC%86%8C%EC%8A%A4%C2%B7%EB%8C%80%EC%83%81%C2%B7Helm%C2%B7Kustomize%20%EC%99%80%20%EC%82%AD%EC%A0%9C%C2%B7finalizer.md) — Kustomize 소스를 GitOps 로 지속 반영

[^kust-labels]: Kustomize 공식 문서 `labels` 필드 — https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/labels/
[^kust-commonlabels]: Kustomize 공식 문서 `commonLabels` 필드(v5.0.0 폐기 예정 안내) — https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/commonlabels/
[^k8s-deploy]: Kubernetes 공식 문서 Deployments(`spec.selector` 불변 안내) — https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
[^kust-images]: Kustomize 공식 문서 `images` 필드 — https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/images/
[^kust-setimage]: kubernetes-sigs/kustomize 공식 소스 `kustomize/commands/edit/set/setimage.go` — https://github.com/kubernetes-sigs/kustomize/blob/master/kustomize/commands/edit/set/setimage.go
[^flux-hr]: Flux 공식 문서 HelmReleases(`valuesFrom`, `reconcile.fluxcd.io/watch`) — https://fluxcd.io/flux/components/helm/helmreleases/
[^kust-genopt]: Kustomize 공식 문서 `generatorOptions` 필드 — https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/generatoroptions/
[^kust-cmgen]: Kustomize 공식 문서 `configMapGenerator` 필드(전역 `disableNameSuffixHash: true` 병합 제약) — https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/configmapgenerator/
[^kust-sort]: Kustomize 공식 문서 `sortOptions` 필드(v5.0.0+, 최상위 한정 적용) — https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/sortoptions/
[^k8s-cm]: Kubernetes 공식 문서 ConfigMaps(볼륨·환경변수·`subPath` 갱신 동작) — https://kubernetes.io/docs/concepts/configuration/configmap/
