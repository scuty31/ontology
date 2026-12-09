import { createRoot } from 'react-dom/client';
import App from './App';
import './style.css';

const root = createRoot(document.getElementById('root')!);
if (new URLSearchParams(location.search).get('perf') === '1') {
  void import('./graph/PerformanceView').then(({ default: PerformanceView }) => root.render(<PerformanceView/>));
} else {
  root.render(<App/>);
}
