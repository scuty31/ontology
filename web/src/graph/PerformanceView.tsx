import cytoscape from 'cytoscape';
import { useEffect, useRef, useState } from 'react';
import type { Edge, Entity } from '../api/client';
import { graphElements, graphStyles } from './GraphView';
import { relationColors } from './labels';

const types = Object.keys(relationColors) as Edge['rel_type'][];
const nodes: Entity[] = Array.from({ length: 300 }, (_, index) => ({
  entity_id: 'synthetic-' + index, name_ko: '기업 ' + index, kind: 'ORG',
  aliases: [], evidence_ids: [], market: index % 2 ? 'KOSPI' : 'UNLISTED', is_resolved: true,
}));
const edges: Edge[] = Array.from({ length: 600 }, (_, index) => ({
  relation_id: 'relation-' + index, rel_type: types[index % types.length],
  src_id: nodes[index % 300].entity_id, dst_id: nodes[(index + (index < 300 ? 1 : 19)) % 300].entity_id,
  traversed: 'FORWARD', method: index % 3 ? 'STRUCTURED_API' : 'LLM',
  confidence: (index % 10) / 10, evidence_ids: [], props: {},
}));

export default function PerformanceView() {
  const host = useRef<HTMLDivElement>(null);
  const [fps, setFps] = useState<number>();
  useEffect(() => {
    const cy = cytoscape({
      container: host.current!, elements: graphElements({ nodes, edges }), style: graphStyles,
      layout: { name: 'grid', rows: 15, padding: 35 },
    });
    const center = cy.pan();
    const startZoom = cy.zoom();
    let frame = 0;
    let count = 0;
    let start: number | undefined;
    function animate(timestamp: number) {
      start ??= timestamp;
      const elapsed = timestamp - start;
      const phase = elapsed / 5000 * Math.PI * 2;
      cy.viewport({
        pan: { x: center.x + 65 * Math.sin(phase), y: center.y + 40 * Math.sin(2 * phase) },
        zoom: startZoom * (1.25 - 0.25 * Math.cos(phase)),
      });
      if (elapsed < 5000) {
        count++;
        frame = requestAnimationFrame(animate);
      } else {
        setFps(count * 1000 / elapsed);
      }
    }
    frame = requestAnimationFrame(animate);
    return () => { cancelAnimationFrame(frame); cy.destroy(); };
  }, []);
  return <section className="graph performance-view">
    <h1>그래프 성능 확인</h1>
    <p>합성 노드 300개 · 엣지 600개 · 실 API 호출 0회</p>
    <div className="graph-frame"><div className="graph-canvas" ref={host} role="img" aria-label="성능 확인 그래프"/></div>
    <p role="status">{fps === undefined ? '5초 동안 측정 중…' : fps.toFixed(1) + ' fps'}</p>
  </section>;
}

