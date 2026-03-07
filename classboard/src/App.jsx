import { Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
// import ProtectedRoute from './components/ProtectedRoute'; // Disabled for now to make it public

import Login from './pages/Login';
import Home from './pages/Home';
import CalendarView from './pages/CalendarView';
import MaterialsView from './pages/MaterialsView';
import ClassRecordsView from './pages/ClassRecordsView';

function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />

      {/* Public Layout Routes - Anyone can view */}
      <Route element={<Layout />}>
        <Route path="/" element={<Home />} />
        <Route path="/calendar" element={<CalendarView />} />
        <Route path="/materials" element={<MaterialsView />} />
        <Route path="/records" element={<ClassRecordsView />} />
      </Route>
    </Routes>
  );
}

export default App;
