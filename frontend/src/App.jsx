import React, { useState, useEffect } from 'react';
import { checkApiHealth, apiRequest } from './services/apiClient';
import Sidebar from './components/layout/Sidebar';
import Header from './components/layout/Header';
import Dashboard from './pages/Dashboard';
import SubmitRequest from './pages/SubmitRequest';
import CampusNavigation from './pages/CampusNavigation';
import BookingScheduling from './pages/BookingScheduling';
import EligibilityChecker from './pages/EligibilityChecker';
import RequestHistory from './pages/RequestHistory';
import AIInsights from './pages/AIInsights';

const TAB_TITLES = {
  dashboard: 'System Dashboard',
  submit: 'Submit Request',
  navigation: 'Campus Navigation Studio',
  booking: 'Booking & Scheduling Studio',
  eligibility: 'Logic & Eligibility Checker',
  history: 'Audit Trail & Request History',
  insights: 'Neural Network Insights',
};

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [health, setHealth] = useState(null);
  const [backendHealthy, setBackendHealthy] = useState(false);
  const [users, setUsers] = useState([]);
  const [selectedUser, setSelectedUser] = useState('u_ali');
  const [theme, setTheme] = useState(() => {
    if (typeof window !== 'undefined') {
      const saved = localStorage.getItem('campusai_theme');
      if (saved) return saved;
      return 'dark';
    }
    return 'light';
  });

  const [navigationParams, setNavigationParams] = useState({
    origin: 'Hostel',
    destination: 'Library',
    graphMode: 'weighted',
    routeResult: null,
  });

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    localStorage.setItem('campusai_theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'));
  };

  const fetchStatusAndUsers = async () => {
    try {
      const healthData = await checkApiHealth();
      setHealth(healthData);
      setBackendHealthy(true);

      const usersData = await apiRequest('/users', { userId: selectedUser });
      if (Array.isArray(usersData)) {
        setUsers(usersData);
      }
    } catch (err) {
      setBackendHealthy(false);
    }
  };

  useEffect(() => {
    fetchStatusAndUsers();
  }, [selectedUser]);

  const currentUserObj =
    users.find((u) => u.user_id === selectedUser) || {
      user_id: selectedUser,
      name: 'Ali',
      role: 'student',
      department: 'CS',
      kb_subject: 'Ali',
    };

  return (
    <div className="app-shell flex h-screen bg-[var(--bg-app)] text-[var(--text-primary)] font-sans antialiased overflow-hidden transition-colors duration-200">
      {/* Sidebar on the Left */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        backendHealthy={backendHealthy}
      />

      {/* Main Content Pane */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Top Header */}
        <Header
          activeTabTitle={TAB_TITLES[activeTab] || 'Dashboard'}
          users={users}
          selectedUser={selectedUser}
          setSelectedUser={setSelectedUser}
          currentUserObj={currentUserObj}
          theme={theme}
          toggleTheme={toggleTheme}
        />

        {/* Scrollable View Content with Entrance Transition Animation */}
        <main className="app-main flex-1 overflow-y-auto px-4 py-6 sm:px-6 lg:px-9 lg:py-8">
          <div key={activeTab} className="max-w-[1440px] mx-auto space-y-7 animate-fade-slide">
            {activeTab === 'dashboard' && (
              <Dashboard
                health={health}
                backendHealthy={backendHealthy}
                setActiveTab={setActiveTab}
                currentUserObj={currentUserObj}
              />
            )}

            {activeTab === 'submit' && (
              <SubmitRequest
                selectedUserId={selectedUser}
                currentUserObj={currentUserObj}
                setActiveTab={setActiveTab}
                onUpdateNavigation={(navData) => {
                  setNavigationParams((prev) => ({
                    ...prev,
                    ...navData,
                  }));
                }}
                onOpenNavigationStudio={(navData) => {
                  setNavigationParams((prev) => ({
                    ...prev,
                    ...navData,
                  }));
                  setActiveTab('navigation');
                }}
              />
            )}

            {activeTab === 'navigation' && (
              <CampusNavigation
                selectedUserId={selectedUser}
                navigationParams={navigationParams}
                setNavigationParams={setNavigationParams}
              />
            )}

            {activeTab === 'booking' && (
              <BookingScheduling selectedUserId={selectedUser} setActiveTab={setActiveTab} />
            )}

            {activeTab === 'eligibility' && (
              <EligibilityChecker selectedUserId={selectedUser} />
            )}

            {activeTab === 'history' && <RequestHistory selectedUserId={selectedUser} />}

            {activeTab === 'insights' && <AIInsights />}
          </div>
        </main>
      </div>
    </div>
  );
}
