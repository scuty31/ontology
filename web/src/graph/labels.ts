import type { Edge } from '../api/client';

export const relationColors: Record<Edge['rel_type'], string> = {
  HOLDS_SHARES: '#2866a7', MEMBER_OF_GROUP: '#537047', GUARANTEES: '#a44924',
  CREDIT_ENHANCEMENT: '#8051a0', SUPPLIES_TO: '#117d80',
};

const enhancements: Record<string, string> = {
  DEBT_ASSUMPTION: '채무인수', FUNDING_SUPPLEMENT: '자금보충',
  COMPLETION_GUARANTEE: '책임준공', OTHER: '기타',
};

export function readText(edge: Edge, key: string) {
  const value = edge.props?.[key];
  return typeof value === 'string' && value.trim() ? value : undefined;
}

function readNumber(edge: Edge, key: string) {
  const value = edge.props?.[key];
  const number = typeof value === 'string' && value.trim() ? Number(value) : value;
  return typeof number === 'number' && Number.isFinite(number) ? number : undefined;
}

export function enhancementLabel(edge: Edge) {
  const code = readText(edge, 'enhancement_type');
  return code && Object.hasOwn(enhancements, code) ? enhancements[code] : undefined;
}

export function quantityLabel(edge: Edge) {
  if (edge.rel_type === 'HOLDS_SHARES') {
    const ratio = readNumber(edge, 'share_ratio');
    const shares = readNumber(edge, 'shares');
    return (ratio === undefined ? '—' : ratio + '%') + ' / ' + (shares === undefined ? '—' : shares + '주');
  }
  const currency = readText(edge, 'currency');
  const amount = readNumber(edge, currency === 'KRW' ? 'amount_krw' : 'amount_orig');
  const formatted = amount === undefined || !currency ? '—'
    : currency + ' ' + amount.toLocaleString('ko-KR', { maximumFractionDigits: 20 });
  if (edge.rel_type !== 'GUARANTEES' && edge.rel_type !== 'CREDIT_ENHANCEMENT') return formatted;
  const basis = readText(edge, 'amount_basis');
  return formatted + ' (' + (basis === 'LIMIT' ? '한도' : basis === 'BALANCE' ? '잔액' : '기준 미상') + ')';
}

export function edgeLabel(edge: Edge) {
  return [edge.rel_type, enhancementLabel(edge), quantityLabel(edge)].filter(Boolean).join(' · ');
}

