import type { components, operations } from './schema';

export type Entity = components['schemas']['Entity'];
export type Edge = components['schemas']['PathEdge'];
export type Evidence = components['schemas']['Evidence'];
export type FinancialFact = components['schemas']['FinancialFact'];
type Coverage = operations['coverage_api_v1_meta_coverage_get']['responses'][200]['content']['application/json'];
const base = (import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8010/api/v1').replace(/\/$/, '');

export class ApiError extends Error {
  constructor(public detail: string, public status = 0) {
    super(status === 404 ? '요청한 자료를 찾을 수 없습니다.' :
      status === 422 ? '입력한 검색 조건을 확인하세요.' :
      status >= 500 ? '서버에서 요청을 처리할 수 없습니다.' :
      status ? '요청을 완료할 수 없습니다.' : '서버에 연결할 수 없습니다. API(8010)가 켜져 있는지 확인하세요.');
  }
}

export function resultHeaders(headers: Headers) {
  return Object.fromEntries([...headers].filter(([name]) => name.toLowerCase().startsWith('x-kgraph-')));
}

async function get<T>(path: string, params = new URLSearchParams()): Promise<T> {
  let response: Response;
  try {
    response = await fetch(base + path + (params.size ? '?' + params : ''), { credentials: 'omit' });
  } catch (error) {
    throw new ApiError(String(error));
  }
  if (!response.ok) {
    const body = await response.text();
    let detail = body;
    try {
      const problem = JSON.parse(body) as components['schemas']['ErrorBody'];
      detail = [problem.error.code, problem.error.message].filter(Boolean).join(' · ');
    } catch { /* Keep raw diagnostics when the server returns plain text. */ }
    throw new ApiError(detail || response.statusText, response.status);
  }
  return response.json() as Promise<T>;
}

export function search(query: string, listed: boolean) {
  return get<Entity[]>('/entities', new URLSearchParams({ q: query, limit: '20', listed_only: String(listed) }));
}

export function entity(id: string) { return get<Entity>('/entities/' + encodeURIComponent(id)); }
export function evidence(id: string) { return get<Evidence>('/evidence/' + encodeURIComponent(id)); }
export function coverage() { return get<Coverage>('/meta/coverage'); }
export function relations(id: string, date: string) {
  const params = new URLSearchParams({ direction: 'BOTH' });
  if (date) params.set('as_of', date);
  return get<Edge[]>('/entities/' + encodeURIComponent(id) + '/relations', params);
}
export function financials(id: string, years: number[], date: string) {
  const params = new URLSearchParams();
  years.forEach(year => params.append('years', String(year)));
  if (date) params.set('as_of', date);
  return get<FinancialFact[]>('/entities/' + encodeURIComponent(id) + '/financials', params);
}

export function evidenceUrl(item: Evidence) {
  if (item.url) {
    try {
      const url = new URL(item.url);
      if (['https:', 'http:'].includes(url.protocol)) return url.href;
    } catch { /* A malformed source URL can still have a valid receipt number. */ }
  }
  return item.rcept_no ? 'https://dart.fss.or.kr/dsaf001/main.do?rcpNo=' + encodeURIComponent(item.rcept_no) : null;
}
