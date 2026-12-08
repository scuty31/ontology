import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import App from './App';
import { resultHeaders, search } from './api/client';

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
const company = { entity_id:'A', name_ko:'태영건설', stock_code:'009410', name_en:'Taeyoung', market:'KOSPI', induty_code:'100', is_resolved:true };
const edge = { relation_id:'r1', rel_type:'HOLDS_SHARES', src_id:'A', dst_id:'B', method:'STRUCTURED_API', confidence:1, evidence_ids:['e1','e2'], props:{share_ratio:20, shares:300, basis_date:'2022-01-01', disclosed_at:'2022-03-01'} };

function setup() {
  const fetcher = vi.fn(async (address: string) => {
    const url = new URL(address);
    const key = url.pathname.replace('/api/v1','');
    const data: Record<string,unknown> = {
      '/entities':[company], '/entities/A':company, '/entities/B':{...company, entity_id:'B', name_ko:'상대기업'},
      '/entities/A/relations':[edge, {...edge, relation_id:'r2', props:{share_ratio:null}}, {...edge, relation_id:'r3', props:{share_ratio:0}},
        {...edge, relation_id:'r4', rel_type:'GUARANTEES', props:{amount_orig:1200000,currency:'USD',amount_basis:'LIMIT'}}],
      '/evidence/e1':{url:'https://dart.fss.or.kr/report',rcept_no:'111',report_name:'원문'},
      '/evidence/e2':{rcept_no:'222',report_name:'공시'},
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
});
