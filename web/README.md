# KGraph 기업 관계 탐색

프로젝트 루트 아래 `web/`에서 Node v26.6.0과 npm 11.18.0으로 실행한다.

```sh
npm ci
npm test
npm run build
npm run dev
```

브라우저에서 Vite가 출력한 로컬 주소(기본 5173)를 연다. API 기본 주소는 `http://127.0.0.1:8010/api/v1`이며 실행 환경 변수 `VITE_API_BASE`로 바꿀 수 있다. 실데이터 조회에는 실행 중인 API와 해당 브라우저 origin에 대한 CORS 허용이 필요하다. 테스트는 가짜 fetch를 쓴다.

`npm run gen:api`는 루트 가상환경의 FastAPI 앱에서 OpenAPI를 내보내고 `openapi-typescript`로 `src/api/schema.d.ts`를 다시 생성한다. API 변경 후 실행한다.

## 관계 그래프

기업을 선택하면 1홉 관계를 볼 수 있습니다. 이웃 노드를 더블클릭하면 같은 기준 시점의 이웃을 최대 30개 더 불러옵니다. 엣지나 관계 표의 행을 선택하면 근거가 열립니다.

성능 측정은 웹 주소에 `?perf=1`을 붙여 실행합니다. 합성 노드 300개와 엣지 600개를 이동·확대하며 5초 동안의 FPS를 표시합니다.
