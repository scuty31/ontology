import { useEffect, useRef, useState } from 'react';
import { relations } from '../api/client';
import type { Edge, Entity, entity, evidence } from '../api/client';
import EvidencePanel from './EvidencePanel';
import GraphView from './GraphView';

function neighborIds(id: string, edges: Edge[]) {
  return [...new Set(edges.map(edge => edge.src_id === id ? edge.dst_id : edge.src_id))].filter(other => other !== id);
}

export default function CompanyGraph({ company, edges, limited, date, selected, onSelect, getEntity, getEvidence }: {
  company: Entity; edges: Edge[]; limited?: boolean; date: string; selected?: string;
  onSelect: (id: string) => void; getEntity: typeof entity; getEvidence: typeof evidence;
}) {
  const initialIds = neighborIds(company.entity_id, edges);
  const [graph, setGraph] = useState({ nodes: [company], edges });
  const [focusedNode, setFocusedNode] = useState<Entity>();
  const [status, setStatus] = useState('');
  const [loading, setLoading] = useState(true);
  const mounted = useRef(false);
  const busy = useRef(false);
  const expanded = useRef(new Set([company.entity_id]));

  async function loadNodes(ids: string[]) {
    const results = await Promise.allSettled(ids.map(getEntity));
    return results.flatMap(result => result.status === 'fulfilled' ? [result.value] : []);
  }

  useEffect(() => {
    let active = true;
    mounted.current = true;
    const ids = initialIds.slice(0, 50);
    loadNodes(ids).then(nodes => {
      if (!active) return;
      setGraph({ nodes: [company, ...nodes], edges });
      if (nodes.length < ids.length) setStatus('일부 이웃 정보를 불러오지 못했습니다.');
      setLoading(false);
    });
    return () => { active = false; mounted.current = false; };
  }, [company, edges, getEntity]);

  const selectedEdge = graph.edges.find(edge => edge.relation_id === selected);
  const missingId = selectedEdge && [selectedEdge.src_id, selectedEdge.dst_id]
    .find(id => !graph.nodes.some(node => node.entity_id === id));
  useEffect(() => {
    if (loading || !missingId) return;
    let active = true;
    getEntity(missingId).then(node => { if (active) setFocusedNode(node); },
      () => { if (active) setStatus('선택한 관계의 이웃 정보를 불러오지 못했습니다.'); });
    return () => { active = false; };
  }, [missingId, loading, getEntity]);

  const visibleNodes = missingId && focusedNode?.entity_id === missingId ? [...graph.nodes, focusedNode] : graph.nodes;
  const visibleIds = new Set(visibleNodes.map(node => node.entity_id));
  const omittedNeighbors = initialIds.filter(other => !visibleIds.has(other)).length;

  async function expand(id: string) {
    if (loading || busy.current || expanded.current.has(id)) return;
    busy.current = true;
    setStatus('이웃 조회 중…');
    try {
      const { edges: nextEdges, limited: nextLimited } = await relations(id, date);
      const known = new Set(visibleNodes.map(node => node.entity_id));
      const candidates = neighborIds(id, nextEdges).filter(other => !known.has(other));
      const ids = candidates.slice(0, 30);
      const nodes = await loadNodes(ids);
      if (!mounted.current) return;
      nodes.forEach(node => known.add(node.entity_id));
      const next = nextEdges.filter(edge => known.has(edge.src_id) && known.has(edge.dst_id));
      setGraph({
        nodes: [...visibleNodes, ...nodes],
        edges: [...new Map([...graph.edges, ...next].map(edge => [edge.relation_id, edge])).values()],
      });
      if (nodes.length === ids.length) expanded.current.add(id);
      const omitted = candidates.length - ids.length;
      setStatus(nodes.length < ids.length ? '일부 이웃 정보를 불러오지 못했습니다.'
        : omitted ? '확장 한도에 도달했습니다. 외 ' + omitted + '개' + (nextLimited ? ' 이상' : '')
        : nextLimited ? (nodes.length ? '이웃 ' + nodes.length + '개 추가. 관계 목록이 잘려 이웃이 더 있을 수 있습니다.'
          : '받은 관계 목록에는 새 이웃이 없습니다. 목록이 잘려 이웃이 더 있을 수 있습니다.')
        : nodes.length ? '이웃 ' + nodes.length + '개 추가' : '새 이웃이 없습니다.');
    } catch (error) {
      if (mounted.current) setStatus(String(error));
    } finally {
      busy.current = false;
    }
  }

  const highlight = selectedEdge && (!missingId || focusedNode?.entity_id === missingId)
    ? { nodeIds: [selectedEdge.src_id, selectedEdge.dst_id], edgeIds: [selectedEdge.relation_id] } : undefined;
  return <>
    <GraphView nodes={visibleNodes} edges={graph.edges} highlight={highlight}
      onSelectNode={expand} onSelectEdge={onSelect}/>
    {omittedNeighbors > 0 && !loading && <p>외 {omittedNeighbors}개{limited ? ' 이상' : ''}</p>}
    <p role="status">{loading ? '이웃 조회 중…' : status}</p>
    {selectedEdge && <EvidencePanel evidenceIds={selectedEdge.evidence_ids} edge={selectedEdge} getEvidence={getEvidence}/>}
  </>;
}

