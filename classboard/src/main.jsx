import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import './index.css';
import App from './App.jsx';

// Since this SPA runs on /classboard/ in production but / in dev, 
// basename handles the prefix dynamically if we detect we're not running local vite server
const isProduction = import.meta.env.PROD;
const basename = isProduction ? '/classboard' : '/';

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter basename={basename}>
      <App />
    </BrowserRouter>
  </StrictMode>,
);
