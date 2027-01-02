import type { FinancialFact, Missing } from '../api/client';

export const ACCOUNTS: [FinancialFact['account'], string][] = [
  ['REVENUE', '매출액'], ['OPERATING_INCOME', '영업이익'], ['NET_INCOME', '당기순이익'],
  ['TOTAL_ASSETS', '자산총계'], ['TOTAL_LIABILITIES', '부채총계'], ['TOTAL_EQUITY', '자본총계'],
];
export const NO_DATA = '자료 없음';
export const NOT_LOADED = '적재 안 함';
export const FOREIGN = '외화 공시';

const CELL_TEXT = { OUT_OF_RANGE: NOT_LOADED, FOREIGN_CURRENCY: FOREIGN, NO_DATA };
const YEAR_TEXT = {
  OUT_OF_RANGE: '이 시스템의 적재 범위 밖입니다.',
  FOREIGN_CURRENCY: '외화로 공시해 이 시스템에 싣지 않았습니다. 원화로 환산한 값도 없습니다.',
  NO_DATA: '이 시스템에 자료가 없습니다. 공시가 없다는 뜻은 아닙니다.',
};

/** 기준 연도 Y = (기준 시점 또는 오늘)의 연도 - 1. 열은 Y-2, Y-1, Y. */
export function financialYears(date: string, today = new Date()): number[] {
  const year = date ? Number(date.slice(0, 4)) : today.getFullYear();
  return [year - 3, year - 2, year - 1];
}

export function formatKrw(value: number) {
  return Math.round(value).toLocaleString('en-US', { maximumFractionDigits: 0 }).replace(/^-0$/, '0');
}

export default function FinancialTable({ facts, years, missing = {} }: {
  facts: FinancialFact[]; years: number[]; missing?: Missing;
}) {
  const byKey = new Map(facts.map(f => [f.fiscal_year + ':' + f.account, f]));
  const divLabel = (year: number) => {
    const divs = new Set(facts.filter(f => f.fiscal_year === year).map(f => f.fs_div));
    return ['CFS', 'OFS'].filter(d => divs.has(d as 'CFS' | 'OFS')).map(d => d === 'CFS' ? '연결' : '별도').join('·');
  };
  return <>
    <div className="scroll"><table className="financials"><thead><tr><th>계정 (원)</th>
      {years.map(y => <th key={y}>FY{y}{divLabel(y) && <>{' '}<small>{divLabel(y)}</small></>}</th>)}</tr></thead>
    <tbody>{ACCOUNTS.map(([account, label]) => <tr key={account}><th scope="row">{label}</th>
      {years.map(y => {
        const fact = byKey.get(y + ':' + account);
        return <td key={y} className={fact ? 'num' : 'nodata'}>
          {fact ? formatKrw(fact.value_krw) : CELL_TEXT[missing[y] ?? 'NO_DATA']}</td>;
      })}</tr>)}</tbody></table></div>
    {years.filter(y => !facts.some(f => f.fiscal_year === y)).map(y =>
      <p key={y}>FY{y}: {YEAR_TEXT[missing[y] ?? 'NO_DATA']}</p>)}
  </>;
}
