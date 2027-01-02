import type { components, operations } from './schema';

export type Entity = components['schemas']['Entity'];
export type Edge = components['schemas']['PathEdge'];
export type Evidence = components['schemas']['Evidence'];
export type FinancialFact = components['schemas']['FinancialFact'];
type Coverage = operations['coverage_api_v1_meta_coverage_get']['responses'][200]['content']['application/json'];
export type MissingReason = 'OUT_OF_RANGE' | 'FOREIGN_CURRENCY' | 'NO_DATA';
export type Missing = Record<string, MissingReason>;
export type RelationList = { edges: Edge[]; total?: number; limited: boolean; truncated: boolean; missing: Missing };
export type FinancialList = { facts: FinancialFact[]; missing: Missing };
const base = (import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8010/api/v1').replace(/\/$/, '');

export class ApiError extends Error {
  constructor(public detail: string, public status = 0) {
    super(status === 404 ? '요청한 자료를 찾을 수 없습니다.' :
      status === 422 ? '입력한 검색 조건을 확인하세요.' :
      status === 504 ? '시간 안에 처리하지 못했습니다. 조회 범위를 줄여 주세요.' :
      status >= 500 ? '서버에서 요청을 처리할 수 없습니다.' :
      status ? '요청을 완료할 수 없습니다.' : '서버에 연결할 수 없습니다. API(8010)가 켜져 있는지 확인하세요.');
  }
}

export function resultHeaders(headers: Headers) {
  return Object.fromEntries([...headers].filter(([name]) => name.toLowerCase().startsWith('x-kgraph-')));
}

/** X-KGraph-Missing(키=이유,...). 모르는 이유는 NO_DATA 로 읽는다. */
function parseMissing(headers: Headers): Missing {
  const value = headers.get('X-KGraph-Missing');
  if (!value || value === 'none') return {};
  return Object.fromEntries(value.split(',').map(item => {
    const [key, reason] = item.split('=').map(part => part.trim());
    return [key, reason === 'OUT_OF_RANGE' || reason === 'FOREIGN_CURRENCY' ? reason : 'NO_DATA'];
  }));
}

async function get<T>(path: string, params = new URLSearchParams()): Promise<T> {
  return (await getWithHeaders<T>(path, params)).body;
}

async function getWithHeaders<T>(path: string, params: URLSearchParams): Promise<{ body: T; headers: Headers }> {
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
  return { body: await response.json() as T, headers: response.headers };
}

export function search(query: string, listed: boolean) {
  return get<Entity[]>('/entities', new URLSearchParams({ q: query, limit: '20', listed_only: String(listed) }));
}

export function entity(id: string) { return get<Entity>('/entities/' + encodeURIComponent(id)); }
export function evidence(id: string) { return get<Evidence>('/evidence/' + encodeURIComponent(id)); }
export function coverage() { return get<Coverage>('/meta/coverage'); }
export async function relations(id: string, date: string, direction: 'OUT' | 'BOTH' = 'BOTH',
  relType?: Edge['rel_type']): Promise<RelationList> {
  const params = new URLSearchParams({ direction });
  if (relType) params.set('rel_types', relType);
  if (date) params.set('as_of', date);
  const { body, headers } = await getWithHeaders<Edge[]>('/entities/' + encodeURIComponent(id) + '/relations', params);
  const total = headers.get('X-KGraph-Result-Total');
  return {
    edges: body, total: total === null ? undefined : Number(total),
    limited: headers.get('X-KGraph-Result-Limited') === 'true',
    truncated: headers.get('X-KGraph-Truncated') === 'true', missing: parseMissing(headers),
  };
}
export async function financials(id: string, years: number[], date: string): Promise<FinancialList> {
  const params = new URLSearchParams();
  years.forEach(year => params.append('years', String(year)));
  if (date) params.set('as_of', date);
  const { body, headers } = await getWithHeaders<FinancialFact[]>('/entities/' + encodeURIComponent(id) + '/financials', params);
  return { facts: body, missing: parseMissing(headers) };
}

const RANGE_LABELS: [Edge['rel_type'], string][] = [['HOLDS_SHARES', '지분'], ['MEMBER_OF_GROUP', '기업집단']];

/** 적재 범위 밖인 관계 유형의 안내 문구. 없으면 undefined. */
export function rangeNotice(missing: Missing) {
  const names = RANGE_LABELS.filter(([type]) => missing[type] === 'OUT_OF_RANGE').map(([, name]) => name);
  return names.length
    ? `기준 시점이 적재 범위보다 앞이라 ${names.join('·')} 관계를 싣지 않았습니다. 관계가 없다는 뜻이 아닙니다.`
    : undefined;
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
