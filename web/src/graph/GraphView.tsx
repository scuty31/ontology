import cytoscape from 'cytoscape';
import { useEffect, useRef, useState } from 'react';
import type { Edge, Entity } from '../api/client';
import { edgeLabel, relationColors } from './labels';

export interface GraphViewProps {
  nodes: Entity[];
  edges: Edge[];
  highlight?: { nodeIds: string[]; edgeIds: string[] };
  onSelectNode?(id: string): void;
  onSelectEdge?(relationId: string): void;
  filters?: { relTypes?: Edge['rel_type'][]; minConfidence?: number };
  headless?: boolean;
}

const anonymousHint = '보고회사별 익명 표기 — 해마다 같은 회사라는 보장 없음';

export function graphElements({ nodes, edges, filters, highlight }: GraphViewProps): cytoscape.ElementDefinition[] {
  const ids = new Set(nodes.map(node => node.entity_id));
  return [
    ...nodes.map(node => {
      const kind = node.entity_id.startsWith('ANO:') ? 'anonymous' : node.entity_id.startsWith('GRP:') ? 'group'
        : node.kind === 'ORG' ? (['KOSPI', 'KOSDAQ', 'KONEX'].includes(node.market) ? 'listed' : 'org')
        : node.kind.toLowerCase();
      return {
        data: { id: node.entity_id, label: node.name_ko, hint: kind === 'anonymous' ? anonymousHint : node.name_ko },
        classes: [kind, !node.is_resolved && 'unresolved', highlight && (highlight.nodeIds.includes(node.entity_id) ? 'emphasis' : 'dim')].filter(Boolean).join(' '),
      };
    }),
    ...edges.filter(edge => ids.has(edge.src_id) && ids.has(edge.dst_id)
      && (!filters?.relTypes || filters.relTypes.includes(edge.rel_type))
      && edge.confidence >= (filters?.minConfidence ?? 0)).map(edge => ({
      data: {
        id: 'edge:' + edge.relation_id, relationId: edge.relation_id, source: edge.src_id, target: edge.dst_id,
        hint: edgeLabel(edge), color: relationColors[edge.rel_type], weight: 1 + 4 * Math.max(0, Math.min(1, edge.confidence)),
      },
      classes: [edge.method === 'LLM' && 'llm', highlight && (highlight.edgeIds.includes(edge.relation_id) ? 'emphasis' : 'dim')].filter(Boolean).join(' '),
    })),
  ];
}

export const graphStyles: cytoscape.StylesheetJson = [
  { selector: 'node', style: { label: 'data(label)', 'font-size': 10, color: '#172b43', 'background-color': '#b7d2e8', 'text-valign': 'bottom', 'text-margin-y': 4, 'text-wrap': 'ellipsis', 'text-max-width': '105px' } },
  { selector: '.listed', style: { shape: 'round-rectangle' } },
  { selector: '.org', style: { shape: 'ellipse' } },
  { selector: '.person', style: { shape: 'diamond' } },
  { selector: '.group', style: { shape: 'hexagon' } },
  { selector: '.anonymous', style: { shape: 'triangle' } },
  { selector: '.unresolved', style: { 'border-style': 'dashed', 'border-width': 2, 'border-color': '#172b43' } },
  { selector: 'edge', style: { width: 'data(weight)', 'line-color': 'data(color)', 'target-arrow-color': 'data(color)', 'target-arrow-shape': 'triangle', 'curve-style': 'bezier' } },
  { selector: '.llm', style: { 'line-style': 'dashed' } },
  { selector: '.dim', style: { opacity: 0.22 } },
  { selector: 'node.emphasis', style: { 'background-color': '#e4a448' } },
];

export default function GraphView(props: GraphViewProps) {
  const host = useRef<HTMLDivElement>(null);
  const core = useRef<cytoscape.Core | null>(null);
  const callbacks = useRef(props);
  callbacks.current = props;
  const [hint, setHint] = useState('');
  const { nodes, edges, highlight, filters, headless } = props;

  useEffect(() => {
    const cy = cytoscape({ container: headless ? undefined : host.current!, headless, styleEnabled: true, style: graphStyles, minZoom: 0.15, maxZoom: 3 });
    core.current = cy;
    cy.on('dbltap', 'node', event => callbacks.current.onSelectNode?.(event.target.id()));
    cy.on('tap', 'edge', event => callbacks.current.onSelectEdge?.(event.target.data('relationId')));
    cy.on('mouseover', 'node, edge', event => setHint(event.target.data('hint')));
    cy.on('mouseout', 'node, edge', () => setHint(''));
    return () => { core.current = null; cy.destroy(); };
  }, [headless]);

  useEffect(() => {
    const cy = core.current!;
    const elements = graphElements({ nodes, edges, filters });
    const previous = new Set(cy.elements().map(element => element.id()));
    cy.json({ elements });
    if (elements.length !== previous.size || elements.some(element => !previous.has(String(element.data.id)))) {
      if (elements.length) cy.layout({ name: 'circle', padding: 44 }).run();
    }
  }, [nodes, edges, filters, headless]);

  useEffect(() => {
    const cy = core.current!;
    cy.batch(() => {
      cy.nodes().forEach(node => {
        const selected = !!highlight?.nodeIds.includes(node.id());
        node.toggleClass('emphasis', selected);
        node.toggleClass('dim', !!highlight && !selected);
      });
      cy.edges().forEach(edge => {
        const selected = !!highlight?.edgeIds.includes(edge.data('relationId'));
        edge.toggleClass('emphasis', selected);
        edge.toggleClass('dim', !!highlight && !selected);
      });
    });
  }, [nodes, edges, filters, highlight, headless]);

  return <>
    <ul className="graph-legend" aria-label="관계 유형 범례">{Object.entries(relationColors).map(([name, color], index) =>
      <li key={name} title={name}><span style={{ backgroundColor: color }}/>{['지분 보유', '집단 소속', '보증', '신용보강', '공급'][index]}</li>)}</ul>
    <div className="graph-frame">
      <div ref={host} className="graph-canvas" role="img" aria-label="관계 그래프"/>
      {hint && <output className="graph-hint">{hint}</output>}
    </div>
    <p className="graph-count">노드 {nodes.length}개 · 관계 {graphElements({ nodes, edges, filters }).length - nodes.length}개</p>
  </>;
}

