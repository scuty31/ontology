import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import App from './App';
import { resultHeaders, search } from './api/client';
import type { GraphViewProps } from './graph/GraphView';

vi.mock('./graph/GraphView', () => ({
  default: ({ nodes, edges, highlight, onSelectNode, onSelectEdge }: GraphViewProps) =>
    <div aria-label="관계 그래프">
      <p>그래프 노드 {nodes.length}개</p>
      {nodes.map(node => <button key={node.entity_id} onDoubleClick={() => onSelectNode?.(node.entity_id)}>
        노드 {node.entity_id}</button>)}
      {edges.filter(edge => nodes.some(node => node.entity_id === edge.src_id)
        && nodes.some(node => node.entity_id === edge.dst_id)).map(edge => <button key={edge.relation_id} aria-pressed={highlight?.edgeIds.includes(edge.relation_id)}
        onClick={() => onSelectEdge?.(edge.relation_id)}>엣지 {edge.relation_id}</button>)}
    </div>,
}));

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
const company = { entity_id:'A', name_ko:'태영건설', stock_code:'009410', name_en:'Taeyoung', market:'KOSPI', induty_code:'100', is_resolved:true };
const edge = { relation_id:'r1', rel_type:'HOLDS_SHARES', src_id:'A', dst_id:'B', method:'STRUCTURED_API', confidence:1, evidence_ids:['e1','e2'], props:{share_ratio:20, shares:300, basis_date:'2022-01-01', disclosed_at:'2022-03-01'} };

function setup(overrides: Record<string, unknown> = {}) {
  const fetcher = vi.fn(async (address: string) => {
    const url = new URL(address);
    const key = url.pathname.replace('/api/v1','');
    const data: Record<string,unknown> = {
      '/entities':[company], '/entities/A':company, '/entities/B':{...company, entity_id:'B', name_ko:'상대기업'},
      '/entities/A/relations':[edge, {...edge, relation_id:'r2', props:{share_ratio:null}}, {...edge, relation_id:'r3', props:{share_ratio:0}},
        {...edge, relation_id:'r4', rel_type:'GUARANTEES', props:{amount_orig:1200000,currency:'USD',amount_basis:'LIMIT'}}],
      '/evidence/e1':{url:'https://dart.fss.or.kr/report',rcept_no:'111',report_name:'원문'},
      '/evidence/e2':{rcept_no:'222',report_name:'공시'},
      '/entities/A/financials':[],
      '/meta/coverage':{relations:{by_year:{2021:50,2024:70}}},
      ...overrides,
    };
    return new Response(JSON.stringify(data[key]), { status: key in data ? 200 : 404 });
  });
  vi.stubGlobal('fetch', fetcher);
  render(<App/>);
  return fetcher;
}

describe('기업 관계 탐색', () => {
  it('기업 검색부터 상세·근거·기준일·관계 필터까지 연결한다', async () => {
    const fetcher = setup();
    fireEvent.change(screen.getByRole('searchbox'), {target:{value:'009410'}});
    fireEvent.click(await screen.findByRole('button', {name:/태영건설/}));
    expect(await screen.findByText('Taeyoung')).toBeTruthy();
    expect(await screen.findAllByText('상대기업')).toHaveLength(2);
    expect(screen.getByText('20% / 300주')).toBeTruthy();
    expect(screen.getByText('USD 1,200,000 (한도)')).toBeTruthy();
    expect(screen.getAllByText('HOLDS_SHARES')).toHaveLength(1);
    const [original] = await screen.findAllByRole('link',{name:'원문'});
    expect(original.getAttribute('href')).toBe('https://dart.fss.or.kr/report');
    expect(original.getAttribute('target')).toBe('_blank');
    expect(original.getAttribute('rel')).toBe('noopener noreferrer');
    expect(screen.getAllByRole('link',{name:'공시'})[0].getAttribute('href')).toContain('rcpNo=222');
    fireEvent.click(screen.getByRole('checkbox',{name:/관계 보기\(2건\)/}));
    expect(screen.getAllByText('HOLDS_SHARES')).toHaveLength(3);
    expect(fetcher.mock.calls.filter(([u]) => new URL(u).pathname.endsWith('/entities/B'))).toHaveLength(1);
    expect(fetcher.mock.calls.find(([u]) => u.includes('/relations'))?.[0]).not.toContain('as_of');
    fireEvent.change(screen.getByLabelText('기준 시점'),{target:{value:'2024-01-31'}});
    await waitFor(() => expect(fetcher.mock.calls.some(([u]) => u.includes('/relations') && new URL(u).searchParams.get('as_of') === '2024-01-31')).toBe(true));
  });
  it.each([[404,'찾을 수 없습니다'],[422,'검색 조건'],[503,'처리할 수 없습니다']] as const)('HTTP %i 메시지와 진단을 보인다', async (status,message) => {
    vi.stubGlobal('fetch',vi.fn(async () => new Response(JSON.stringify({error:{code:'ERROR',message:'details'}}),{status})));
    render(<App/>);
    fireEvent.change(screen.getByRole('searchbox'),{target:{value:'기업'}});
    const alert = await screen.findByRole('alert');
    expect(alert.textContent).toContain(message);
    expect(alert.querySelector('details')?.textContent).toContain('ERROR · details');
  });
  it('연결 오류와 결과 상한 헤더를 해석한다', async () => {
    vi.stubGlobal('fetch',vi.fn().mockRejectedValue(new TypeError('offline')));
    await expect(search('기업',false)).rejects.toThrow('서버에 연결할 수 없습니다');
    expect(resultHeaders(new Headers({'X-KGraph-Result-Total':'12','Content-Type':'application/json'}))).toEqual({'x-kgraph-result-total':'12'});
  });
  it('관계 쪽을 이동하고 숨김 포함 전환 시 첫 쪽과 재무 칸을 표시한다', async () => {
    const rows = Array.from({ length: 11 }, (_, i) => ({ ...edge, relation_id: 'row' + i, props: { share_ratio: i + 1 } }));
    setup({ '/entities/A/relations': [...rows, { ...edge, props: { share_ratio: 0 } }] });
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: '태영건설' } });
    fireEvent.click(await screen.findByRole('button', { name: /태영건설/ }));
    expect(await screen.findByRole('heading', { name: '재무 정보' })).toBeTruthy();
    expect(await screen.findAllByText(/이 시스템에 자료가 없습니다\. 공시가 없다는 뜻은 아닙니다\./)).toHaveLength(3);
    const previous = await screen.findByRole<HTMLButtonElement>('button', { name: '이전' });
    const next = screen.getByRole<HTMLButtonElement>('button', { name: '다음' });
    expect(previous.disabled).toBe(true);
    expect(next.disabled).toBe(false);
    expect(screen.getByText('1 / 2')).toBeTruthy();
    fireEvent.click(next);
    expect(next.disabled).toBe(true);
    expect(previous.disabled).toBe(false);
    expect(screen.getByText('2 / 2')).toBeTruthy();
    fireEvent.click(previous);
    expect(screen.getByText('1 / 2')).toBeTruthy();
    fireEvent.click(next);
    fireEvent.click(screen.getByRole('checkbox', { name: /관계 보기\(1건\)/ }));
    expect(screen.getByText('1 / 2')).toBeTruthy();
    expect(previous.disabled).toBe(true);
  });

  describe('재무 3개년 칸', () => {
    const fact = (year: number, account: string, value: number, fs_div = 'CFS') =>
      ({ fact_id: `f${year}${account}`, entity_id: 'A', fiscal_year: year, account, value_krw: value, fs_div, disclosed_at: `${year + 1}-03-19`, evidence_ids: ['e1'] });
    const open = async () => {
      fireEvent.change(screen.getByRole('searchbox'), { target: { value: '태영건설' } });
      fireEvent.click(await screen.findByRole('button', { name: /태영건설/ }));
    };
    const finRequest = (fetcher: ReturnType<typeof setup>) =>
      fetcher.mock.calls.map(([u]) => new URL(u)).find(u => u.pathname.endsWith('/financials'));

    it('값이 있는 연도와 없는 연도가 섞이면 숫자와 자료 없음을 보이고 0을 쓰지 않는다', async () => {
      const year = new Date().getFullYear() - 1;
      setup({ '/entities/A/financials': [fact(year, 'REVENUE', 1234567890), fact(year, 'NET_INCOME', -500, 'OFS')] });
      await open();
      expect(await screen.findByText('1,234,567,890')).toBeTruthy();
      expect(screen.getByText('-500')).toBeTruthy();
      expect(screen.getAllByText('자료 없음')).toHaveLength(16);
      expect(screen.getByRole('columnheader', { name: new RegExp(`FY${year} 연결·별도`) })).toBeTruthy();
      expect(screen.getByRole('columnheader', { name: `FY${year - 2}` })).toBeTruthy();
      expect(screen.queryByText('0')).toBeNull();
      expect(screen.queryByText(/공개된 주요 재무 자료가 없습니다/)).toBeNull();
    });
    it('빈 목록이면 18칸 모두 자료 없음과 안내 문구를 보인다', async () => {
      setup();
      await open();
      expect(await screen.findAllByText('자료 없음')).toHaveLength(18);
      expect(screen.getAllByText(/^FY\d{4}: 이 시스템에 자료가 없습니다\. 공시가 없다는 뜻은 아닙니다\.$/)).toHaveLength(3);
      expect(screen.queryByText('0')).toBeNull();
      for (const label of ['매출액', '영업이익', '당기순이익', '자산총계', '부채총계', '자본총계']) expect(screen.getByText(label)).toBeTruthy();
    });
    it('기준 시점을 고르면 그 연도 기준 3개년과 as_of를 요청한다', async () => {
      const fetcher = setup({ '/entities/A/financials': [fact(2022, 'TOTAL_ASSETS', 77, 'OFS')] });
      fireEvent.change(screen.getByLabelText('기준 시점'), { target: { value: '2024-01-31' } });
      await open();
      await screen.findByText('77');
      const url = finRequest(fetcher)!;
      expect(url.searchParams.getAll('years')).toEqual(['2021', '2022', '2023']);
      expect(url.searchParams.get('as_of')).toBe('2024-01-31');
      expect(screen.getByRole('columnheader', { name: 'FY2022 별도' })).toBeTruthy();
    });
    it('기준 시점이 비면 as_of 없이 오늘 기준 연도를 요청한다', async () => {
      const fetcher = setup();
      await open();
      await screen.findAllByText('자료 없음');
      const url = finRequest(fetcher)!;
      const year = new Date().getFullYear();
      expect(url.searchParams.getAll('years')).toEqual([String(year - 3), String(year - 2), String(year - 1)]);
      expect(url.searchParams.has('as_of')).toBe(false);
    });
    it('실제 값이 0이면 0으로 표시해 자료 없음과 구분한다', async () => {
      const year = new Date().getFullYear() - 1;
      setup({ '/entities/A/financials': [fact(year, 'NET_INCOME', 0)] });
      await open();
      expect(await screen.findByText('0')).toBeTruthy();
      expect(screen.getAllByText('자료 없음')).toHaveLength(17);
    });
    it('재무 API 오류는 사용자 메시지로 보인다', async () => {
      const fetcher = vi.fn(async (address: string) => {
        const key = new URL(address).pathname.replace('/api/v1', '');
        if (key.endsWith('/financials')) return new Response(JSON.stringify({ error: { code: 'UPSTREAM', message: 'down' } }), { status: 503 });
        const data: Record<string, unknown> = { '/entities': [company], '/entities/A': company, '/entities/A/relations': [], '/meta/coverage': {} };
        return new Response(JSON.stringify(data[key]), { status: key in data ? 200 : 404 });
      });
      vi.stubGlobal('fetch', fetcher);
      render(<App />);
      await open();
      const alert = await screen.findByRole('alert');
      expect(alert.textContent).toContain('처리할 수 없습니다');
      expect(alert.textContent).toContain('UPSTREAM · down');
    });
  });

  it('같은 기준일로 그래프를 확장하고 이웃 30개까지만 조회하며 선택 엣지의 근거를 표시한다', async () => {
    const neighbors = Array.from({ length: 32 }, (_, i) => 'N' + i);
    const fetcher = setup({
      '/entities/A/relations': [edge],
      '/entities/B/relations': [edge, ...neighbors.map(id => ({ ...edge, relation_id: id, src_id: 'B', dst_id: id }))],
      ...Object.fromEntries(neighbors.map(id => ['/entities/' + id, { ...company, entity_id: id }])),
    });
    expect(await screen.findByText('관계 기준연도 2021·2024')).toBeTruthy();
    expect(screen.getByRole('banner').textContent).not.toMatch(/FY|적재 사업연도/);
    fireEvent.change(screen.getByLabelText('기준 시점'), { target: { value: '2024-01-31' } });
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: '태영건설' } });
    fireEvent.click(await screen.findByRole('button', { name: /태영건설/ }));
    expect(await screen.findByText('그래프 노드 2개')).toBeTruthy();
    fireEvent.doubleClick(screen.getByRole('button', { name: '노드 B' }));
    expect(await screen.findByText('그래프 노드 32개')).toBeTruthy();
    expect(screen.getByText(/외 2개/)).toBeTruthy();
    const requests = fetcher.mock.calls.map(([url]) => new URL(url));
    expect(requests.find(url => url.pathname.endsWith('/B/relations'))?.searchParams.get('as_of')).toBe('2024-01-31');
    expect(requests.filter(url => /\/entities\/N\d+$/.test(url.pathname))).toHaveLength(30);
    expect(requests.filter(url => url.pathname.endsWith('/entities/B'))).toHaveLength(1);
    fireEvent.click(screen.getByText('20% / 300주'));
    expect(screen.getByRole('button', { name: '엣지 r1' }).getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(screen.getByRole('button', { name: '엣지 N0' }));
    expect(await screen.findByRole('heading', { name: '관계 근거' })).toBeTruthy();
    expect((await screen.findAllByRole('link', { name: '공시 원문 열기' }))[0].getAttribute('target')).toBe('_blank');
  });

  it('초기 50개 이웃 밖에 있는 관계도 표에서 고르면 그래프에 강조한다', async () => {
    const neighbors = Array.from({ length: 51 }, (_, i) => 'N' + i);
    setup({
      '/entities/A/relations': neighbors.map((id, index) => ({
        ...edge, relation_id: id, dst_id: id, props: { share_ratio: index + 1 },
      })),
      ...Object.fromEntries(neighbors.map(id => ['/entities/' + id, { ...company, entity_id: id }])),
    });
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: '태영건설' } });
    fireEvent.click(await screen.findByRole('button', { name: /태영건설/ }));
    expect(await screen.findByText('그래프 노드 51개')).toBeTruthy();
    expect(screen.getByText('외 1개')).toBeTruthy();
    expect(screen.queryByRole('button', { name: '엣지 N50' })).toBeNull();
    const next = screen.getByRole('button', { name: '다음' });
    for (let page = 1; page < 6; page++) fireEvent.click(next);
    fireEvent.click(screen.getByText('51% / —'));
    expect((await screen.findByRole('button', { name: '엣지 N50' })).getAttribute('aria-pressed')).toBe('true');
  });
});
