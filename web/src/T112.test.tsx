import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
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

const company = (id: string) =>
  ({ entity_id: id, kind: 'ORG', name_ko: '회사' + id, stock_code: '000000', market: 'KOSPI', is_resolved: true });
const share = (src: string, dst: string) => ({ relation_id: src + dst, rel_type: 'HOLDS_SHARES', src_id: src, dst_id: dst,
  method: 'STRUCTURED_API', confidence: 1, evidence_ids: [], props: { share_ratio: 10, basis_date: '2025-12-31' } });

type Reply = { body: unknown; headers?: Record<string, string> };
const last = new Date().getFullYear() - 1;
const [first, second, third] = [last - 2, last - 1, last];

async function open({ id = 'A', names = ['B'], financials = { body: [] } as Reply,
  extra = {} as Record<string, Reply> } = {}) {
  const fetcher = vi.fn(async (address: string) => {
    const key = new URL(address).pathname.replace('/api/v1', '');
    const replies: Record<string, Reply> = {
      '/entities': { body: [company(id)] }, '/meta/coverage': { body: {} },
      ...Object.fromEntries([id, ...names].map(n => ['/entities/' + encodeURIComponent(n), { body: company(n) }])),
      [`/entities/${encodeURIComponent(id)}/relations`]: { body: [share(id, 'B')] },
      [`/entities/${encodeURIComponent(id)}/financials`]: financials,
      ...extra,
    };
    const reply = replies[key] ?? { body: [] };
    return new Response(JSON.stringify(reply.body), { headers: reply.headers });
  });
  vi.stubGlobal('fetch', fetcher);
  render(<App/>);
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: '회사' } });
  fireEvent.click(await screen.findByRole('button', { name: /^회사/ }));
  await screen.findByRole('heading', { name: '관계' });
  return fetcher;
}

const FOREIGN = (year: number) => `FY${year}: 외화로 공시해 이 시스템에 싣지 않았습니다. 원화로 환산한 값도 없습니다.`;
const columns = () => {
  const rows = [...document.querySelectorAll('table.financials tbody tr')];
  return [0, 1, 2].map(i => rows.map(row => row.querySelectorAll('td')[i].textContent));
};
const six = (text: string) => Array(6).fill(text);

describe('외화 공시', () => {
  it('세 이유가 한 해씩이면 칸과 문구가 각각 맞다', async () => {
    await open({ financials: { body: [], headers: {
      'X-KGraph-Missing': `${first}=OUT_OF_RANGE,${second}=FOREIGN_CURRENCY,${third}=NO_DATA` } } });
    await screen.findByText(FOREIGN(second));
    expect(columns()).toEqual([six('적재 안 함'), six('외화 공시'), six('자료 없음')]);
    expect(screen.getByText(`FY${first}: 이 시스템의 적재 범위 밖입니다.`)).toBeTruthy();
    expect(screen.getByText(`FY${third}: 이 시스템에 자료가 없습니다. 공시가 없다는 뜻은 아닙니다.`)).toBeTruthy();
    expect(screen.getAllByText(/^FY\d{4}:/)).toHaveLength(3);
  });
  it('값이 있는 연도와 외화 연도가 섞이고 모르는 이유는 자료 없음이다', async () => {
    await open({ financials: { body: [{ fiscal_year: first, account: 'REVENUE', value_krw: 5, fs_div: 'CFS' }],
      headers: { 'X-KGraph-Missing': `${second}=FOREIGN_CURRENCY,${third}=SOMETHING_ELSE` } } });
    await screen.findByText(FOREIGN(second));
    expect(columns()).toEqual([['5', ...Array(5).fill('자료 없음')], six('외화 공시'), six('자료 없음')]);
    expect(screen.queryByText(new RegExp(`^FY${first}:`))).toBeNull();
    expect(screen.getByText(`FY${third}: 이 시스템에 자료가 없습니다. 공시가 없다는 뜻은 아닙니다.`)).toBeTruthy();
  });
});

describe('펼친 목록의 문구', () => {
  const added = '이웃 2개 추가. 관계 목록이 잘려 이웃이 더 있을 수 있습니다.';
  const none = '받은 관계 목록에는 새 이웃이 없습니다. 목록이 잘려 이웃이 더 있을 수 있습니다.';
  it.each([
    ['true', 2, added], ['true', 0, none],
    ['false', 2, '이웃 2개 추가'], ['false', 0, '새 이웃이 없습니다.'],
    [undefined, 2, '이웃 2개 추가'], [undefined, 0, '새 이웃이 없습니다.'],
  ] as [string | undefined, number, string][])('잘림 %s, 추가 %i개', async (limited, count, message) => {
    const ids = ['C', 'D'].slice(0, count);
    const headers: Record<string, string> = limited === undefined ? {} : { 'X-KGraph-Result-Limited': limited };
    await open({ names: ['B', ...ids], extra: {
      '/entities/B/relations': { body: [share('A', 'B'), ...ids.map(n => share('B', n))], headers } } });
    await screen.findByText('그래프 노드 2개');
    await waitFor(() => expect(screen.getByRole('status').textContent).toBe(''));
    fireEvent.doubleClick(screen.getByRole('button', { name: '노드 B' }));
    await waitFor(() => expect(screen.getByRole('status').textContent).toBe(message));
  });
});

describe('재무 부분', () => {
  const requests = (fetcher: Awaited<ReturnType<typeof open>>) =>
    fetcher.mock.calls.filter(([u]) => new URL(u).pathname.endsWith('/financials'));

  it('기업집단에는 제목, 표, 문구, 요청이 없고 관계 표와 그래프는 있다', async () => {
    const fetcher = await open({ id: 'GRP:9' });
    expect(await screen.findByText('그래프 노드 2개')).toBeTruthy();
    expect(await screen.findByRole('checkbox', { name: /관계 보기/ })).toBeTruthy();
    expect(screen.getByRole('table')).toBeTruthy();
    expect(screen.queryByRole('heading', { name: '재무 정보' })).toBeNull();
    expect(document.querySelector('table.financials')).toBeNull();
    expect(screen.queryByText(/^FY\d{4}:|재무 조회 중/)).toBeNull();
    expect(requests(fetcher)).toHaveLength(0);
  });
  it('일반 기업에는 재무가 그대로 있다', async () => {
    const fetcher = await open();
    expect(await screen.findByRole('heading', { name: '재무 정보' })).toBeTruthy();
    await waitFor(() => expect(document.querySelector('table.financials')).toBeTruthy());
    expect(requests(fetcher)).toHaveLength(1);
  });
});
