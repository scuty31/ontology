import cytoscape from 'cytoscape';
import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import type { Edge, Entity, Evidence } from '../api/client';
import EvidencePanel from './EvidencePanel';
import GraphView, { graphElements, graphStyles } from './GraphView';
import { enhancementLabel, quantityLabel, relationColors } from './labels';

afterEach(cleanup);

const company: Entity = { entity_id: 'A', kind: 'ORG', name_ko: '상장사', market: 'KOSPI',
  is_resolved: true, aliases: [], evidence_ids: [] };
const nodes: Entity[] = [
  company, { ...company, entity_id: 'B', market: 'UNLISTED' },
  { ...company, entity_id: 'P', kind: 'PERSON' },
  { ...company, entity_id: 'GRP:x', kind: 'GROUP' },
  { ...company, entity_id: 'ANO:x', kind: 'ANONYMOUS', is_resolved: false },
];
const usd: Edge = { relation_id: 'guarantee', src_id: 'A', dst_id: 'B', rel_type: 'GUARANTEES',
  traversed: 'FORWARD', method: 'LLM', confidence: 0.5, evidence_ids: ['doc'],
  props: { currency: 'USD', amount_orig: 12000000, amount_krw: 84000000, amount_basis: 'LIMIT', extraction_id: 'ext:fixture' } };

it('다섯 관계 색·노드 모양 및 LLM·신뢰도·미해소·강조 스타일을 적용한다', () => {
  const edges = (Object.keys(relationColors) as Edge['rel_type'][]).map((rel_type, index) => ({
    ...usd, rel_type, relation_id: String(index), dst_id: nodes[1 + index % 4].entity_id,
    confidence: index / 4, method: index === 0 ? 'LLM' as const : 'RULE' as const,
  }));
  render(<GraphView nodes={nodes} edges={edges} headless/>);
  expect(screen.getByText('노드 5개 · 관계 5개')).toBeTruthy();
  expect(screen.getByRole('list', { name: '관계 유형 범례' }).children).toHaveLength(5);
  const options = { nodes, edges, highlight: { nodeIds: ['A'], edgeIds: ['0'] } };
  const cy = cytoscape({ headless: true, styleEnabled: true, style: graphStyles, elements: graphElements(options) });
  try {
    expect(cy.nodes().map(node => node.style('shape'))).toEqual(['round-rectangle', 'ellipse', 'diamond', 'hexagon', 'triangle']);
    expect(cy.getElementById('ANO:x').style('border-style')).toBe('dashed');
    expect(cy.getElementById('ANO:x').data('hint')).toContain('해마다 같은 회사라는 보장 없음');
    expect(new Set(cy.edges().map(edge => edge.style('line-color'))).size).toBe(5);
    expect(cy.edges().map(edge => edge.style('line-style'))).toEqual(['dashed', 'solid', 'solid', 'solid', 'solid']);
    expect(cy.edges().map(edge => parseFloat(edge.style('width')))).toEqual([1, 2, 3, 4, 5]);
    expect(cy.getElementById('A').style('opacity')).toBe('1');
    expect(cy.getElementById('edge:0').style('opacity')).toBe('1');
    expect(cy.getElementById('edge:1').style('opacity')).toBe('0.22');
    expect(cy.getElementById('B').style('opacity')).toBe('0.22');
    expect(graphElements({ nodes, edges, filters: { relTypes: ['SUPPLIES_TO'], minConfidence: 0.7 } })).toHaveLength(6);
  } finally {
    cy.destroy();
  }
});

it('원통화와 한도·잔액·기준 미상 및 신용보강 유형을 표시한다', () => {
  expect(quantityLabel(usd)).toBe('USD 12,000,000 (한도)');
  const krw = { ...usd, props: { currency: 'KRW', amount_orig: 99, amount_krw: 300, amount_basis: 'BALANCE' } };
  expect(quantityLabel(krw)).toBe('KRW 300 (잔액)');
  expect(quantityLabel({ ...krw, props: { ...krw.props, amount_basis: 'UNSPECIFIED' } })).toBe('KRW 300 (기준 미상)');
  expect(quantityLabel({ ...usd, props: { currency: 'USD', amount_orig: 10 } })).toBe('USD 10 (기준 미상)');
  expect(quantityLabel({ ...usd, props: { currency: 'USD', amount_orig: false } })).toBe('— (기준 미상)');
  expect(enhancementLabel({ ...usd, props: { enhancement_type: 'DEBT_ASSUMPTION' } })).toBe('채무인수');
  expect(enhancementLabel({ ...usd, props: { enhancement_type: 'COMPLETION_GUARANTEE' } })).toBe('책임준공');
});

it('근거 내용·DART 링크·추출 방식·LLM 준비 상태를 표시한다', async () => {
  const doc: Evidence = {
    evidence_id: 'doc', source_type: 'DART_DOC', report_name: '사업보고서', rcept_dt: '2025-03-01',
    rcept_no: '202503010001', section_id: 'sec:fixture', snippet: '보증을 제공했습니다.',
    bsns_year: 2024, api_endpoint: null, doc_locator: null, url: null,
  };
  const getEvidence = vi.fn().mockResolvedValue(doc);
  render(<EvidencePanel evidenceIds={usd.evidence_ids} edge={usd} getEvidence={getEvidence}/>);
  expect((await screen.findByRole('link')).getAttribute('href')).toContain('rcpNo=202503010001');
  expect(screen.getByRole('link').getAttribute('target')).toBe('_blank');
  for (const text of ['사업보고서', '보증을 제공했습니다.', '섹션 sec:fixture', 'ext:fixture']) expect(screen.getByText(text)).toBeTruthy();
  expect(screen.getByText(/DART 공시 원문 · 접수일 2025-03-01/)).toBeTruthy();
  expect(screen.getByText(/LLM · 신뢰도 0.5/)).toBeTruthy();
  expect(screen.getByText(/추출 정보 조회 준비 중/)).toBeTruthy();
  expect(screen.getByText(/USD 12,000,000 \(한도\)/)).toBeTruthy();
  expect(screen.queryByText(/84,000,000/)).toBeNull();
  expect(getEvidence).toHaveBeenCalledWith('doc');
});

