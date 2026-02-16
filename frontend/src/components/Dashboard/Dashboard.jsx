import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { analyticsAPI } from '../../services/api';
import useAuthStore from '../../store/useAuthStore';
import axios from 'axios';

const SUBJECTS = [
  { id: 'python_programming', name: 'Python', color: 'bg-green-500' },
  { id: 'data_structures', name: 'Data Structures', color: 'bg-blue-500' },
  { id: 'machine_learning', name: 'Machine Learning', color: 'bg-purple-500' },
  { id: 'deep_learning', name: 'Deep Learning', color: 'bg-indigo-500' },
  { id: 'ai_fundamentals', name: 'AI Fundamentals', color: 'bg-violet-500' },
  { id: 'web_development', name: 'Web Dev', color: 'bg-orange-500' },
  { id: 'databases', name: 'Databases', color: 'bg-cyan-500' },
  { id: 'cloud_devops', name: 'Cloud & DevOps', color: 'bg-sky-500' },
  { id: 'cybersecurity', name: 'Cybersecurity', color: 'bg-red-500' },
  { id: 'software_engineering', name: 'Software Engineering', color: 'bg-indigo-600' },
];

const Dashboard = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const [stats, setStats] = useState(null);
  const [quizHistory, setQuizHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [statsRes, historyRes] = await Promise.all([
        analyticsAPI.overview(),
        axios.get('http://localhost:5000/api/quiz/history', { withCredentials: true })
      ]);
      setStats(statsRes.data);
      setQuizHistory(historyRes.data.sessions || []);
    } catch (error) {
      console.error('Failed to load data:', error);
    }
    setLoading(false);
  };

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center">
      <div className="text-xl text-gray-600">Loading...</div>
    </div>;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-800">🎓 QuizAI</h1>
          <div className="flex items-center gap-4">
            <button 
              onClick={() => navigate('/analytics')}
              className="px-4 py-2 text-sm bg-blue-100 text-blue-700 hover:bg-blue-200 rounded-lg font-medium"
            >
              📊 Analytics
            </button>
            <span className="text-gray-600">Welcome, {user?.username}!</span>
            <button onClick={handleLogout} className="px-4 py-2 text-sm bg-gray-100 hover:bg-gray-200 rounded-lg">
              Logout
            </button>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-sm text-gray-500 mb-2">Overall Mastery</div>
            <div className="text-3xl font-bold text-blue-600">{(stats?.overall_mastery * 100 || 30).toFixed(0)}%</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-sm text-gray-500 mb-2">Questions Answered</div>
            <div className="text-3xl font-bold text-gray-800">{stats?.total_questions || 0}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-sm text-gray-500 mb-2">Topics Completed</div>
            <div className="text-3xl font-bold text-green-600">{stats?.completed_topics || 0}/200</div>
          </div>
        </div>

        {/* Weak Topics */}
        {stats?.weak_topics && stats.weak_topics.length > 0 && (
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6 mb-8">
            <h3 className="text-lg font-semibold text-yellow-800 mb-3">⚠️ Focus Areas</h3>
            <div className="space-y-2">
              {stats.weak_topics.map((t, i) => (
                <div key={i} className="text-yellow-700">• {t.topic} ({(t.mastery * 100).toFixed(0)}%)</div>
              ))}
            </div>
            <button 
              onClick={() => navigate('/recommendations')}
              className="mt-4 text-yellow-800 hover:text-yellow-900 font-medium text-sm"
            >
              View Recommendations →
            </button>
          </div>
        )}

        {/* Quiz History */}
        {quizHistory.length > 0 && (
          <div className="bg-white rounded-lg shadow p-6 mb-8">
            <h3 className="text-xl font-bold text-gray-800 mb-4">📜 Recent Quiz History</h3>
            <div className="space-y-3">
              {quizHistory.slice(0, 5).map((session, i) => (
                <div key={i} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50">
                  <div>
                    <div className="font-semibold text-gray-800">
                      {session.subject ? session.subject.replace('_', ' ') : 'Assessment'} Quiz
                    </div>
                    <div className="text-sm text-gray-500">
                      {new Date(session.completed_at).toLocaleDateString()} at {new Date(session.completed_at).toLocaleTimeString()}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-blue-600">
                      {session.correct_answers}/{session.questions_answered}
                    </div>
                    <div className="text-sm text-gray-500">
                      {((session.correct_answers / session.questions_answered) * 100).toFixed(0)}%
                    </div>
                  </div>
                </div>
              ))}
            </div>
            {quizHistory.length > 5 && (
              <button 
                onClick={() => navigate('/analytics')}
                className="mt-4 w-full text-center text-blue-600 hover:text-blue-700 font-medium"
              >
                View All History →
              </button>
            )}
          </div>
        )}

        {/* Subjects */}
        <h2 className="text-2xl font-bold text-gray-800 mb-4">Learning Domains</h2>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          {SUBJECTS.map((subject) => (
            <button
              key={subject.id}
              onClick={() => navigate('/quiz', { state: { subject: subject.id } })}
              className={`${subject.color} text-white p-6 rounded-lg shadow hover:opacity-90 transition`}
            >
              <div className="font-semibold text-center">{subject.name}</div>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
