import { useEffect, useState } from 'react';
import { evidence, evidenceUrl } from '../api/client';
import type { Edge, Evidence } from '../api/client';
import { edgeLabel, readText } from './labels';

const sources: Record<Evidence['source_type'], string> = {
  DART_API: 'DART 공개 API', DART_DOC: 'DART 공시 원문', FTC_API: '공정거래위원회 API',
  DERIVED: '파생 자료', USER: '사용자 자료',
};

function EvidenceItem({ id, getEvidence }: { id: string; getEvidence: typeof evidence }) {
  const [item, setItem] = useState<Evidence>();
  const [error, setError] = useState<string>();
  useEffect(() => {
    let active = true;
    getEvidence(id).then(value => { if (active) setItem(value); },
      reason => { if (active) setError(String(reason)); });
    return () => { active = false; };
  }, [id, getEvidence]);
  if (error) return <p role="alert">{error}</p>;
  if (!item) return <p>근거 조회 중…</p>;
  const url = evidenceUrl(item);
  return <article>
    <h4>{item.report_name || item.evidence_id}</h4>
    <p>{sources[item.source_type]} · 접수일 {item.rcept_dt || '—'}</p>
    {item.section_id && <p>섹션 {item.section_id}</p>}
    {item.snippet && <blockquote>{item.snippet}</blockquote>}
    {url && <a href={url} target="_blank" rel="noopener noreferrer">공시 원문 열기</a>}
  </article>;
}

export default function EvidencePanel({ evidenceIds, edge, getEvidence = evidence }: {
  evidenceIds: string[]; edge?: Edge; getEvidence?: typeof evidence;
}) {
  const extractionId = edge && readText(edge, 'extraction_id');
  return <aside className="evidence-panel">
    <h3>관계 근거</h3>
    {edge && <><p>{edgeLabel(edge)}</p><p>추출 방식 {edge.method} · 신뢰도 {edge.confidence}</p>
      {edge.method === 'LLM' && <p>{extractionId && <><code>{extractionId}</code> · </>}추출 정보 조회 준비 중</p>}</>}
    {evidenceIds.length ? [...new Set(evidenceIds)].map(id => <EvidenceItem key={id} id={id} getEvidence={getEvidence}/>)
      : <p>연결된 근거가 없습니다.</p>}
  </aside>;
}

