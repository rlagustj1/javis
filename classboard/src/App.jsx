import { Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import ProtectedRoute from './components/ProtectedRoute';

import Login from './pages/Login';
import Home from './pages/Home';
import CalendarView from './pages/CalendarView';
import MaterialsView from './pages/MaterialsView';
import SuggestionsView from './pages/SuggestionsView';

function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />

      {/* Protected Layout Routes */}
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route path="/" element={<Home />} />
          <Route path="/calendar" element={<CalendarView />} />
          <Route path="/materials" element={<MaterialsView />} />
          <Route path="/suggestions" element={<SuggestionsView />} />
        </Route>
      </Route>
    </Routes>
  );
}

export default App;
