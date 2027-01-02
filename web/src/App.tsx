import { useEffect, useState } from 'react';
import { ApiError, coverage, entity, evidence, evidenceUrl, financials, rangeNotice, relations, search } from './api/client';
import type { Edge, Entity, Evidence, RelationList } from './api/client';
import FinancialTable, { financialYears } from './financial/FinancialTable';
import CompanyGraph from './graph/CompanyGraph';
import { enhancementLabel, quantityLabel } from './graph/labels';

type Load<T> = { value?: T; error?: Error };
function useLoad<T>(key: string, request: () => Promise<T>): Load<T> {
  const [state, set] = useState<{ key: string; data: Load<T> }>();
  useEffect(() => {
    let active = true;
    if (key) request().then(value => active && set({ key, data: { value } }),
      error => active && set({ key, data: { error } }));
    return () => { active = false; };
  }, [key]);
  return state?.key === key ? state.data : {};
}

function cached<T>(fetcher: (id: string) => Promise<T>) {
  const values = new Map<string, Promise<T>>();
  return (id: string) => {
    const hit = values.get(id);
    if (hit) return hit;
    const pending = fetcher(id).catch(error => { values.delete(id); throw error; });
    values.set(id, pending);
    return pending;
  };
}

function Problem({ error }: { error: Error }) {
  return <aside role="alert">{error.message}<details><summary>오류 상세</summary>
    {error instanceof ApiError ? error.detail : String(error)}</details></aside>;
}

function EvidenceLink({ id, get }: { id: string; get: (id: string) => Promise<Evidence> }) {
  const { value, error } = useLoad(id, () => get(id));
  if (error) return <Problem error={error} />;
  const href = value && evidenceUrl(value);
  return href ? <a href={href} target="_blank" rel="noopener noreferrer">{value?.report_name || id}</a>
    : <span>{value ? id : '조회 중…'}</span>;
}

function Counterparty({ id, get }: { id: string; get: (id: string) => Promise<Entity> }) {
  const result = useLoad(id, () => get(id));
  return result.error ? <Problem error={result.error} /> : <>{result.value?.name_ko || id}</>;
}

function GroupName({ id, get }: { id: string; get: (id: string) => Promise<Entity> }) {
  const result = useLoad(id, () => get(id));
  return <>{result.value?.name_ko || id}</>;
}

function GroupLine({ result, getEntity }: { result: { value?: RelationList; error?: Error }; getEntity: typeof entity }) {
  if (result.error) return <Problem error={result.error} />;
  if (!result.value) return <>조회 중…</>;
  const groups = result.value.edges.filter(edge => edge.rel_type === 'MEMBER_OF_GROUP');
  if (!groups.length) return <>{rangeNotice(result.value.missing) || '이 시스템에 소속 집단 자료가 없습니다.'}</>;
  return <>{groups.map(edge => {
    const basis = String(edge.props?.basis_date ?? '').slice(0, 7);
    return <div key={edge.relation_id}><GroupName id={edge.dst_id} get={getEntity}/>{basis && ` (지정년월 ${basis})`}</div>;
  })}</>;
}

function RelationCount({ list }: { list: RelationList }) {
  if (list.total === undefined) return null;
  if (!list.limited) return <p>전체 {list.total}건</p>;
  return <p>전체 {list.total}건{list.truncated ? ' 이상' : ''} 중 {list.edges.length}건만 불러왔습니다. 나머지는 이 표와 그래프에 없습니다.</p>;
}

function hidden(edge: Edge) {
  const ratio = edge.props?.share_ratio;
  return edge.rel_type === 'HOLDS_SHARES' && (ratio == null || Number(ratio) === 0);
}

function RelationTable({ id, list, getEntity, getEvidence, onSelect, selected }: {
  id: string; list: RelationList; getEntity: typeof entity; getEvidence: typeof evidence;
  onSelect: (id: string) => void; selected?: string;
}) {
  const [all, setAll] = useState(false);
  const [page, setPage] = useState(0);
  const edges = list.edges;
  const notice = rangeNotice(list.missing);
  if (notice && !edges.length) return <p>{notice}</p>;
  const rows = all ? edges : edges.filter(edge => !hidden(edge));
  const pageCount = Math.ceil(rows.length / 10);
  const current = Math.min(page, Math.max(0, pageCount - 1));
  return <>
    {notice && <p>{notice}</p>}
    <RelationCount list={list}/>
    <label><input type="checkbox" checked={all} onChange={e => { setAll(e.target.checked); setPage(0); }} />
      0주·지분율 미기재 관계 보기({edges.filter(hidden).length}건)</label>
    {rows.length === 0 ? <p>{edges.length ? '표시할 관계가 없습니다.' : '이 시스템에 표시할 관계가 없습니다.'}</p> : <div className="scroll"><table><thead><tr>
      {['관계 유형', '상대 기업', '방향', '지분율·주식 수 / 금액', '기준일', '공시일', '종료일', '추출 방식', '신뢰도', '근거'].map(h => <th key={h}>{h}</th>)}
    </tr></thead><tbody>{rows.slice(current*10, current*10+10).map(e => {
      const outgoing = e.src_id === id;
      const enhancement = enhancementLabel(e);
      return <tr key={e.relation_id} onClick={event => { if (!(event.target as HTMLElement).closest('a')) onSelect(e.relation_id); }} className={selected === e.relation_id ? 'selected-relation' : undefined}>
        <td><button type="button" aria-pressed={selected === e.relation_id}>{e.rel_type}{enhancement && <small> · {enhancement}</small>}</button></td><td><Counterparty id={outgoing ? e.dst_id : e.src_id} get={getEntity}/></td>
        <td>{outgoing ? '나감' : '들어옴'}</td><td>{quantityLabel(e)}</td>
        {['basis_date','disclosed_at','valid_to'].map(k => <td key={k}>{String(e.props?.[k] ?? '—')}</td>)}
        <td>{e.method}</td><td>{e.confidence}</td><td>{e.evidence_ids.map(eid => <div key={eid}><EvidenceLink id={eid} get={getEvidence}/></div>)}</td></tr>;
    })}</tbody></table></div>}
    {pageCount > 1 && <nav><button disabled={!current} onClick={() => setPage(current-1)}>이전</button>
      {current+1} / {pageCount}<button disabled={current+1 >= pageCount} onClick={() => setPage(current+1)}>다음</button></nav>}
  </>;
}

export default function App() {
  const [query, setQuery] = useState('');
  const [term, setTerm] = useState('');
  const [listed, setListed] = useState(false);
  const [id, setId] = useState('');
  const [date, setDate] = useState('');
  const [selection, setSelection] = useState<{ key: string; edge: string }>();
  const [getEntity] = useState(() => cached(entity));
  const [getEvidence] = useState(() => cached(evidence));
  useEffect(() => {
    const timer = window.setTimeout(() => setTerm(query.trim()), 300);
    return () => window.clearTimeout(timer);
  }, [query]);
  const results = useLoad(term ? JSON.stringify([term, listed]) : '', () => search(term, listed));
  const detail = useLoad(id, () => getEntity(id));
  const graphKey = id ? JSON.stringify([id,date]) : '';
  const edges = useLoad(graphKey, () => relations(id,date));
  const groupKey = id && !id.startsWith('GRP:') ? graphKey : '';
  const groups = useLoad(groupKey, () => relations(id, date, 'OUT', 'MEMBER_OF_GROUP'));
  const finYears = financialYears(date);
  const fin = useLoad(groupKey, () => financials(id, finYears, date));
  const meta = useLoad('coverage', coverage);
  const coverageRelations = meta.value?.relations;
  const byYear = coverageRelations && typeof coverageRelations === 'object' && 'by_year' in coverageRelations
    ? coverageRelations.by_year : undefined;
  const years = byYear && typeof byYear === 'object' && !Array.isArray(byYear)
    ? Object.keys(byYear).filter(year => /^\d{4}$/.test(year)).sort()
    : [];
  const selected = selection?.key === graphKey ? selection.edge : undefined;
  const selectEdge = (edge: string) => setSelection({ key: graphKey, edge });
  const co = detail.value;
  return <><header><h1>KGraph <small>기업 관계 탐색</small></h1><label>기준 시점 <input type="date" value={date} onChange={e => { setSelection(undefined); setDate(e.target.value); }}/></label>
    <span>관계 기준연도 {years.length ? years.join('·') : meta.error || meta.value ? '—' : '조회 중…'}</span></header>
    <main><section><h2>기업 검색</h2><input type="search" aria-label="기업명 또는 종목코드" placeholder="기업명 또는 종목코드" value={query} onChange={e => setQuery(e.target.value)}/>
    <label><input type="checkbox" checked={listed} onChange={e => setListed(e.target.checked)}/>상장 기업만</label>
    {query.trim() && query.trim() === term && (results.error ? <Problem error={results.error}/> : !results.value ? <p>검색 중…</p> : !results.value.length ? <p>검색 결과가 없습니다.</p> :
      <ul>{results.value.map(c => <li key={c.entity_id}><button aria-pressed={c.entity_id === id} onClick={() => { setSelection(undefined); setId(c.entity_id); }}>{c.name_ko} <small>{c.stock_code}</small></button></li>)}</ul>)}</section>
    <section className="graph"><h2>관계 그래프</h2>{co && edges.value
      ? <CompanyGraph key={graphKey} company={co} edges={edges.value.edges} limited={edges.value.limited} date={date} selected={selected} onSelect={selectEdge} getEntity={getEntity} getEvidence={getEvidence}/>
      : <p>{id ? detail.error || edges.error ? '그래프를 불러오지 못했습니다.' : '관계 조회 중…' : '기업을 선택하세요.'}</p>}</section>
    <section><h2>기업 상세</h2>{!id ? <p>검색 결과에서 기업을 선택하세요.</p> : <>
    {detail.error ? <Problem error={detail.error}/> : co ? <><h3>{co.name_ko}</h3><dl>
      {Object.entries({'영문명':co.name_en,'종목코드':co.stock_code,'시장':co.market,'업종코드':co.induty_code,'해소 여부':co.is_resolved ? '해소' : '미해소'}).map(([k,v]) => <div key={k}><dt>{k}</dt><dd>{v || '—'}</dd></div>)}
      {groupKey && <div><dt>소속 집단</dt><dd><GroupLine key={groupKey} result={groups} getEntity={getEntity}/></dd></div>}</dl></> : <p>기업 정보 조회 중…</p>}
    <h3>관계</h3>{edges.error ? <Problem error={edges.error}/> : edges.value ? <RelationTable key={graphKey} id={id} list={edges.value} getEntity={getEntity} getEvidence={getEvidence} onSelect={selectEdge} selected={selected}/> : <p>관계 조회 중…</p>}
    {groupKey && <><h3>재무 정보</h3>{fin.error ? <Problem error={fin.error}/> : fin.value ? <FinancialTable facts={fin.value.facts} missing={fin.value.missing} years={finYears}/> : <p>재무 조회 중…</p>}</>}</>}</section></main></>;
}
