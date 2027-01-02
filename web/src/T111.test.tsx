import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import App from './App';
import type { GraphViewProps } from './graph/GraphView';

vi.mock('./graph/GraphView', () => ({
  default: ({ nodes, onSelectNode }: GraphViewProps) => <div>
    <p>그래프 노드 {nodes.length}개</p>
    {nodes.map(node => <button key={node.entity_id} onDoubleClick={() => onSelectNode?.(node.entity_id)}>
      노드 {node.entity_id}</button>)}
  </div>,
}));

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

const company = (id: string, name = '회사' + id) =>
  ({ entity_id: id, kind: 'ORG', name_ko: name, stock_code: '000000', market: 'KOSPI', is_resolved: true });
const share = (src: string, dst: string) => ({ relation_id: src + dst, rel_type: 'HOLDS_SHARES', src_id: src, dst_id: dst,
  method: 'STRUCTURED_API', confidence: 1, evidence_ids: [], props: { share_ratio: 10, basis_date: '2025-12-31' } });
const member = (dst: string) => ({ relation_id: 'm' + dst, rel_type: 'MEMBER_OF_GROUP', src_id: 'A', dst_id: dst,
  method: 'STRUCTURED_API', confidence: 1, evidence_ids: [], props: { basis_date: '2026-05-01' } });

type Reply = { body: unknown; headers?: Record<string, string>; status?: number };
const counts = (total: number, limited = false, truncated = false, missing = 'none') => ({
  'X-KGraph-Result-Total': String(total), 'X-KGraph-Result-Limit': '200',
  'X-KGraph-Result-Limited': String(limited), 'X-KGraph-Truncated': String(truncated), 'X-KGraph-Missing': missing,
});

async function open({ id = 'A', relations = { body: [share('A', 'B')], headers: counts(1) } as Reply,
  group = { body: [], headers: counts(0) } as Reply, financials = { body: [] } as Reply,
  names = ['A', 'B'], extra = {} as Record<string, Reply> } = {}) {
  const fetcher = vi.fn(async (address: string) => {
    const url = new URL(address);
    const key = url.pathname.replace('/api/v1', '');
    const replies: Record<string, Reply> = {
      '/entities': { body: [company(id)] }, '/meta/coverage': { body: {} },
      ...Object.fromEntries([id, ...names].map(n => ['/entities/' + n, { body: company(n) }])),
      [`/entities/${id}/relations`]: url.searchParams.get('rel_types') === 'MEMBER_OF_GROUP' ? group : relations,
      [`/entities/${id}/financials`]: financials,
      ...extra,
    };
    const reply = replies[key] ?? { body: { error: { code: 'NOT_FOUND' } }, status: 404 };
    return new Response(JSON.stringify(reply.body), { status: reply.status ?? 200, headers: reply.headers });
  });
  vi.stubGlobal('fetch', fetcher);
  render(<App/>);
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: '회사' } });
  fireEvent.click(await screen.findByRole('button', { name: /^회사/ }));
  await screen.findByRole('heading', { name: '재무 정보' });
  return fetcher;
}

const cut = /건만 불러왔습니다/;

describe('관계 건수', () => {
  it('잘리지 않으면 전체 건수만 보이고 그래프에 "이상"이 없다', async () => {
    const ids = Array.from({ length: 51 }, (_, i) => 'N' + i);
    await open({ relations: { body: ids.map(n => share('A', n)), headers: counts(51) }, names: ['A', ...ids] });
    expect(await screen.findByText('전체 51건')).toBeTruthy();
    expect(await screen.findByText('외 1개')).toBeTruthy();
    expect(screen.queryByText(cut)).toBeNull();
  });
  it.each([[false, '전체 220건 중 51건만 불러왔습니다. 나머지는 이 표와 그래프에 없습니다.'],
    [true, '전체 220건 이상 중 51건만 불러왔습니다. 나머지는 이 표와 그래프에 없습니다.']])(
    '잘린 목록(하한 %s)은 문구와 "외 n개 이상"을 보인다', async (truncated, message) => {
      const ids = Array.from({ length: 51 }, (_, i) => 'N' + i);
      await open({ relations: { body: ids.map(n => share('A', n)), headers: counts(220, true, truncated) },
        names: ['A', ...ids] });
      expect(await screen.findByText(message)).toBeTruthy();
      expect(await screen.findByText('외 1개 이상')).toBeTruthy();
      expect(screen.queryByText(/^전체 \d+건$/)).toBeNull();
    });
  it('헤더가 없으면 200건이어도 건수와 끊김을 말하지 않는다', async () => {
    const rows = Array.from({ length: 200 }, (_, i) => ({ ...share('A', 'B'), relation_id: 'r' + i }));
    await open({ relations: { body: rows } });
    expect(await screen.findByText('1 / 20')).toBeTruthy();
    expect(screen.queryByText(/^전체 /)).toBeNull();
    expect(screen.queryByText(cut)).toBeNull();
    expect(screen.queryByText(/개 이상/)).toBeNull();
  });
  it.each([[true, '확장 한도에 도달했습니다. 외 2개 이상'], [false, '확장 한도에 도달했습니다. 외 2개']])(
    '펼친 목록이 잘림 %s이면 남은 이웃 수 표시가 맞다', async (limited, message) => {
      const ids = Array.from({ length: 32 }, (_, i) => 'N' + i);
      await open({ names: ['A', 'B', ...ids], extra: { '/entities/B/relations': {
        body: ids.map(n => share('B', n)), headers: counts(limited ? 300 : 32, limited) } } });
      await screen.findByText('그래프 노드 2개');
      fireEvent.doubleClick(screen.getByRole('button', { name: '노드 B' }));
      expect(await screen.findByText(message)).toBeTruthy();
    });
});

describe('소속 집단', () => {
  const groupRequest = (fetcher: Awaited<ReturnType<typeof open>>) => fetcher.mock.calls.map(([u]) => new URL(u))
    .find(u => u.searchParams.get('rel_types') === 'MEMBER_OF_GROUP');

  it('따로 물어 집단 이름과 지정년월을 모두 보인다', async () => {
    const fetcher = await open({ group: { body: [member('GRP:1'), member('GRP:2'), share('A', 'B')], headers: counts(3) },
      names: ['A', 'B', 'GRP:1'], extra: { '/entities/GRP%3A1': { body: company('GRP:1', '삼성') } } });
    expect(await screen.findByText(/^삼성 \(/)).toBeTruthy();
    expect(screen.getByText('소속 집단').nextElementSibling?.textContent).toBe('삼성 (지정년월 2026-05)GRP:2 (지정년월 2026-05)');
    const url = groupRequest(fetcher)!;
    expect(url.searchParams.get('direction')).toBe('OUT');
    expect(url.searchParams.has('as_of')).toBe(false);
  });
  it('0건이면 자료 없음 문구를 보인다', async () => {
    await open();
    expect(await screen.findByText('이 시스템에 소속 집단 자료가 없습니다.')).toBeTruthy();
  });
  it('오류는 이 줄에만 보이고 관계 표와 그래프는 나온다', async () => {
    await open({ group: { body: { error: { code: 'UPSTREAM' } }, status: 503 } });
    expect((await screen.findByRole('alert')).closest('dd')).toBeTruthy();
    expect(await screen.findByText('전체 1건')).toBeTruthy();
    expect(await screen.findByText('그래프 노드 2개')).toBeTruthy();
  });
  it('기업집단이면 줄도 요청도 없다', async () => {
    const fetcher = await open({ id: 'GRP:9', names: ['B'], relations: { body: [], headers: counts(0) },
      extra: { '/entities/GRP%3A9': { body: company('GRP:9') }, '/entities/GRP%3A9/relations': { body: [], headers: counts(0) },
        '/entities/GRP%3A9/financials': { body: [] } } });
    expect(await screen.findByText('이 시스템에 표시할 관계가 없습니다.')).toBeTruthy();
    expect(screen.queryByText('소속 집단')).toBeNull();
    expect(groupRequest(fetcher)).toBeUndefined();
  });
});

describe('적재 범위와 빠진 자료', () => {
  const out = 'HOLDS_SHARES=OUT_OF_RANGE,MEMBER_OF_GROUP=OUT_OF_RANGE';
  const notice = (names: string) =>
    `기준 시점이 적재 범위보다 앞이라 ${names} 관계를 싣지 않았습니다. 관계가 없다는 뜻이 아닙니다.`;

  it('관계 0건이고 범위 밖이면 안내만 보인다', async () => {
    await open({ relations: { body: [], headers: counts(0, false, false, out) },
      group: { body: [], headers: counts(0, false, false, 'MEMBER_OF_GROUP=OUT_OF_RANGE') } });
    expect(await screen.findByText(notice('지분·기업집단'))).toBeTruthy();
    expect(await screen.findByText(notice('기업집단'))).toBeTruthy();
    expect(screen.queryByText(/표시할 관계가 없습니다/)).toBeNull();
    expect(screen.queryByText(/^전체 /)).toBeNull();
    expect(screen.queryByRole('checkbox', { name: /관계 보기/ })).toBeNull();
  });
  it('목록이 있어도 빠진 유형의 안내를 보인다', async () => {
    await open({ relations: { body: [member('GRP:1')], headers: counts(1, false, false, 'HOLDS_SHARES=OUT_OF_RANGE') } });
    expect(await screen.findByText(notice('지분'))).toBeTruthy();
    expect(screen.getByText('전체 1건')).toBeTruthy();
  });
  it('관계가 모두 숨겨진 경우는 기존 문구를 둔다', async () => {
    await open({ relations: { body: [{ ...share('A', 'B'), props: { share_ratio: 0 } }], headers: counts(1) } });
    expect(await screen.findByText('표시할 관계가 없습니다.')).toBeTruthy();
  });
  it('재무는 이유별로 칸과 표 아래 문구를 나누고 모르는 이유는 자료 없음이다', async () => {
    const date = new Date().getFullYear();
    const [first, second, third] = [date - 3, date - 2, date - 1];
    await open({ financials: { body: [], headers: {
      'X-KGraph-Missing': `${first}=OUT_OF_RANGE,${second}=NO_DATA,${third}=FOREIGN_CURRENCY` } } });
    expect(await screen.findByText(`FY${first}: 이 시스템의 적재 범위 밖입니다.`)).toBeTruthy();
    for (const year of [second, third]) {
      expect(screen.getByText(`FY${year}: 이 시스템에 자료가 없습니다. 공시가 없다는 뜻은 아닙니다.`)).toBeTruthy();
    }
    expect(screen.getAllByText('적재 안 함')).toHaveLength(6);
    expect(screen.getAllByText('자료 없음')).toHaveLength(12);
    expect(screen.queryByText(/공개된 .* 자료가 없습니다/)).toBeNull();
  });
  it('일부 계정만 빈 연도에는 표 아래 문구가 없다', async () => {
    const year = new Date().getFullYear() - 1;
    await open({ financials: { body: [{ fiscal_year: year, account: 'REVENUE', value_krw: 5, fs_div: 'CFS' }] } });
    expect(await screen.findByText('5')).toBeTruthy();
    expect(screen.queryByText(new RegExp(`^FY${year}:`))).toBeNull();
    expect(screen.getAllByText(/^FY\d{4}:/)).toHaveLength(2);
  });
  it('504는 범위를 줄이라고 안내한다', async () => {
    const timeout = { body: { error: { code: 'TIMEOUT', message: 'limit' } }, status: 504 };
    await open({ financials: timeout });
    const alert = await screen.findByRole('alert');
    expect(alert.textContent).toContain('시간 안에 처리하지 못했습니다. 조회 범위를 줄여 주세요.');
  });
});
