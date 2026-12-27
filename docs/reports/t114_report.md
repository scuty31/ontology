# T-114 웹 의존성 취약점 점검·수정 보고

- 담당: programmer / 날짜: 2026-12-27 / 캔버스: `docs/specs/T-114.md` (D-394)
- 환경: Windows 11, Node v26.6.0, npm 11.18.0, registry `https://registry.npmjs.org/`
- 결과: **4건 중 3건 수정**(critical 2, moderate 1). low 1건(`esbuild`)은 멈춤 조건 1이라 그대로 둔다

## 1. 고치기 전 취약점 (`data/work/t114/audit_before.json`)

| 패키지 | 심각도 | 영향 범위(audit) | 고쳐진 가장 낮은 버전 | 구분 | 끌어오는 곳 | 처리 |
|---|---|---|---|---|---|---|
| `vite` 7.3.1 | critical | 7.0.0 - 7.3.7 | 7.3.8 | 개발 | 직접 의존(`vitest`, `@vitest/mocker`도 사용) | 7.3.8로 올림 |
| `vitest` 4.0.18 | critical | 2.1.0-beta.1 - 4.1.10 | 4.1.12 (아래 설명) | 개발 | 직접 의존 | 4.1.12로 올림 |
| `@vitest/mocker` 4.0.18 | moderate | <=4.1.11 | 4.1.12 | 개발 | `vitest`(같은 버전을 정확히 요구) | `vitest`와 함께 4.1.12 |
| `esbuild` 0.27.7 | low | 0.27.3 - 0.28.0 | 0.28.1 | 개발 | `vite` | **그대로**(3장) |

`vitest` 자체 항목만 보면 4.1.11에서 끝난다. `@vitest/mocker`의 GHSA-qxg6 범위가 4.1.12 미만이고 `vitest`가 mocker를 같은 버전으로 고정하므로 4.1.12가 필요하다.

### 1.1 취약점 번호와 내용

| 패키지 | 번호 | 심각도 | 영향 버전 | 내용(audit 제목 요약) |
|---|---|---|---|---|
| vite | GHSA-p4f5-76q4-ffq7 | critical | >=7.0.0 <7.3.8 | 네트워크에 노출한 개발 서버에서 원격 코드 실행 |
| vite | GHSA-v2wj-q39q-566r | high | >=7.1.0 <=7.3.1 | 쿼리를 붙여 `server.fs.deny` 우회 |
| vite | GHSA-p9ff-h696-f583 | high | >=7.0.0 <=7.3.1 | 개발 서버 WebSocket으로 임의 파일 읽기 |
| vite | GHSA-587h-7wmj-h5pm | high | >=7.0.0 <=7.3.6 | launch-editor, Windows에서 파일 존재 검사 우회 |
| vite | GHSA-4w7w-66w2-5vf9 | moderate | >=7.0.0 <=7.3.1 | 최적화 의존성 `.map` 처리의 경로 조작 |
| vite | GHSA-v6wh-96g9-6wx3 | moderate | >=7.0.0 <=7.3.4 | launch-editor, Windows UNC 경로로 NTLMv2 해시 노출 |
| vite | GHSA-fx2h-pf6j-xcff | moderate | >=7.0.0 <=7.3.4 | Windows 대체 경로로 `server.fs.deny` 우회 |
| vite | GHSA-698v-4r3x-3vcv | moderate | >=7.0.0 <=7.3.6 | launch-editor, Windows에서 `%` 이스케이프 누락 |
| vite | GHSA-r825-w8mm-5pxw | moderate | >=7.0.0 <=7.3.6 | launch-editor, 일부 편집기에서 임의 명령 실행 |
| vite | GHSA-rq7h-c2jc-7f22 | moderate | >=7.0.0 <=7.3.6 | `server.fs.allow` 밖 파일 제공(Windows 아닌 환경) |
| vite | GHSA-9jrq-w75r-8gcw | low | >=7.0.0 <=7.3.6 | 사용자 미들웨어를 통한 교차 출처 스크립트 실행 |
| vitest | GHSA-5xrq-8626-4rwp | critical | >=4.0.0 <4.1.0 | UI 서버가 열려 있으면 임의 파일 읽기·실행 |
| vitest, @vitest/mocker | GHSA-82fw-gwwq-j7x9 | moderate | >=2.1.0 <4.1.11 | 리다이렉트 mock 경로 조작으로 임의 파일 읽기 |
| @vitest/mocker | GHSA-qxg6-89mg-rqv8 | moderate | >=2.1.0-beta.7 <4.1.12 | 인증 없는 mock 등록으로 코드 주입 |
| esbuild | GHSA-g7r4-m6w7-qqqr | low | >=0.27.3 <0.28.1 | Windows에서 개발 서버 실행 시 임의 파일 읽기 |

4건은 패키지 수이고, 권고 번호는 15개다. 실행용 패키지(`cytoscape`, `react`, `react-dom`, `scheduler`)에는 건이 없다.

## 2. 전후 버전

| 패키지 | 전 | 후 | 비고 |
|---|---|---|---|
| `vite` | 7.3.1 | 7.3.8 | `package.json`, 정확한 버전 |
| `vitest` | 4.0.18 | 4.1.12 | `package.json`, 정확한 버전 |
| `@vitest/expect`·`mocker`·`pretty-format`·`runner`·`snapshot`·`spy`·`utils` | 4.0.18 | 4.1.12 | `vitest`를 따라 바뀜 |
| `es-module-lexer` | 1.7.0 | **2.3.2** | `vitest` 4.1.12의 의존 범위. 주 버전이 바뀜 |
| `std-env` | 3.10.0 | **4.3.0** | `vitest` 4.1.12의 의존 범위. 주 버전이 바뀜 |
| `convert-source-map` | 없음 | 2.0.0 | `@vitest/utils` 4.1.12가 새로 요구 |
| `esbuild` | 0.27.7 | 0.27.7 | 바꾸지 않음 |

- 명령: `npm --prefix web install --save-exact --save-dev vite@7.3.8 vitest@4.1.12`. `audit fix`와 `overrides`는 쓰지 않았다.
- 위 명령이 `jsdom` 줄을 알파벳 순으로 옮겨, `package.json`은 원래 순서로 되돌리고 버전 두 곳만 바꿨다. 그 상태로 `npm ci`가 종료 코드 0이고 잠금 파일은 바뀌지 않았다.
- 잠금 파일 비교(`data/work/t114/lockdiff.txt`): 항목 181 → 182, 변경 11, 추가 1, 삭제 0. 모든 항목의 받는 주소가 `registry.npmjs.org`이고 `integrity`가 있다.

**pm 확인 필요**: `es-module-lexer`와 `std-env`의 주 버전 변경은 멈춤 조건으로 보지 않았다. 취약 패키지가 아니고 프로젝트가 직접 쓰지 않으며, `vitest`가 선언한 범위 안에서 `overrides` 없이 정해지기 때문이다. 조건 1을 전이 의존성 전체에 적용한다면 `vitest` 수정(critical 포함)은 사용자 승인이 필요하다.

## 3. 남은 건 (`data/work/t114/audit_after.json`: low 1, 나머지 0)

`esbuild` 0.27.7, GHSA-g7r4-m6w7-qqqr. 고쳐진 0.28.1은 `0.x`의 가운데 숫자가 바뀌므로 멈춤 조건 1이다. `vite` 7.3.8의 허용 범위는 `^0.27.0 || ^0.28.0`이라 조건 2(범위 밖·`overrides`)에는 해당하지 않는다.

| 선택지 | 내용 | 따르는 것 |
|---|---|---|
| A. 그대로 둔다(권장) | 변경 없음 | `npm ci`가 low 1건을 계속 알린다 |
| B. `esbuild`를 0.28.1 이상으로 | 허용 범위 안에서 잠금 파일 갱신 | 0.x 주 버전 변경 승인 필요. 새 버전의 설치 스크립트가 생긴다. 시험하지 않았다 |
| C. `vite` 8로 | 주 버전 변경 | 범위 확대. 이번에 확인하지 않았다 |

A를 권하는 근거: 개발 전용이고 low다. 권고 제목은 개발 서버 실행을 조건으로 드는데, `web/package.json`의 스크립트에는 esbuild 서버를 직접 띄우는 명령이 없고 개발 서버는 vite의 것이다. 이는 제목과 설정을 보고 한 추정이며 권고 본문은 읽지 않았다.

## 4. 시험과 빌드

| 확인 | 전 | 후(스크래치 사본) | 후(프로젝트) |
|---|---|---|---|
| `npm --prefix web ci` | 0 | 0 | 0 |
| `npm --prefix web test` | 17 passed, 파일 2 (v4.0.18) | 17 passed, 파일 2 (v4.1.12) | 17 passed, 파일 2 |
| `npm --prefix web run build`(타입 검사 포함) | 0 | 0 | 돌리지 않음 |

- 전후 빌드의 산출물 파일 이름(내용 해시)이 같다(`index-BOyIcnJz.js`, `index-CyUZ94Q1.css`, `PerformanceView-Cc1sK9_n.js`). 500 kB 묶음 경고는 전부터 있던 것이다.
- `web/src`, `web/openapi.json`, `web/vite.config.ts`, `web/tsconfig.json`은 바뀌지 않았다.
- `allow-scripts` 경고(`esbuild@0.27.7` postinstall)는 전과 같다. 새로 허용한 설치 스크립트는 없다.
- 프로젝트 `web/node_modules`는 5173 LISTEN 0을 확인한 뒤 `npm ci`로 다시 설치했다.

## 5. 한계

- 개발 서버 기동과 화면 동작은 확인하지 않았다(5173을 쓰지 않는 작업, QA Q5 몫).
- audit 결과는 2026-12-27 시점의 registry 기준이다. 권고 본문은 따로 열어 보지 않았다.
- README의 Node·npm 문구와 어긋나는 점은 없다.
