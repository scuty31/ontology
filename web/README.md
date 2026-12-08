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
