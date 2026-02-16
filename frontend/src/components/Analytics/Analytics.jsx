import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar } from 'recharts';
import axios from 'axios';

const Analytics = () => {
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAnalytics();
  }, []);

  const loadAnalytics = async () => {
    try {
      const res = await axios.get('http://localhost:5000/api/analytics/detailed', { withCredentials: true });
      setData(res.data);
    } catch (error) {
      console.error('Failed to load analytics:', error);
    }
    setLoading(false);
  };

  if (loading || !data) {
    return <div className="min-h-screen flex items-center justify-center">
      <div className="text-xl text-gray-600">Loading analytics...</div>
    </div>;
  }

  const subjectData = data.subject_masteries?.map(s => ({
    subject: s.subject.replace(/_/g, ' '),
    mastery: (s.mastery * 100).toFixed(0)
  })) || [];

  const progressData = data.progress_over_time?.map(p => ({
    date: new Date(p.date).toLocaleDateString(),
    accuracy: (p.accuracy * 100).toFixed(0)
  })) || [];

  const difficultyData = [
    { level: 'Level 1', correct: data.difficulty_stats?.level_1?.correct || 0, total: data.difficulty_stats?.level_1?.total || 0 },
    { level: 'Level 2', correct: data.difficulty_stats?.level_2?.correct || 0, total: data.difficulty_stats?.level_2?.total || 0 },
    { level: 'Level 3', correct: data.difficulty_stats?.level_3?.correct || 0, total: data.difficulty_stats?.level_3?.total || 0 },
    { level: 'Level 4', correct: data.difficulty_stats?.level_4?.correct || 0, total: data.difficulty_stats?.level_4?.total || 0 },
    { level: 'Level 5', correct: data.difficulty_stats?.level_5?.correct || 0, total: data.difficulty_stats?.level_5?.total || 0 },
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-800">📊 Analytics Dashboard</h1>
          <button 
            onClick={() => navigate('/dashboard')}
            className="px-4 py-2 text-sm bg-gray-100 hover:bg-gray-200 rounded-lg"
          >
            ← Back to Dashboard
          </button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Overall Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-sm text-gray-500 mb-2">Overall Mastery</div>
            <div className="text-3xl font-bold text-blue-600">{(data.overall_mastery * 100).toFixed(0)}%</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-sm text-gray-500 mb-2">Total Questions</div>
            <div className="text-3xl font-bold text-gray-800">{data.total_questions}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-sm text-gray-500 mb-2">Average Accuracy</div>
            <div className="text-3xl font-bold text-green-600">{(data.avg_accuracy * 100).toFixed(0)}%</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-sm text-gray-500 mb-2">Completed Topics</div>
            <div className="text-3xl font-bold text-purple-600">{data.completed_topics}/200</div>
          </div>
        </div>

        {/* Subject Mastery Radar */}
        {subjectData.length > 0 && (
          <div className="bg-white rounded-lg shadow p-6 mb-8">
            <h3 className="text-xl font-bold text-gray-800 mb-4">Subject Mastery Overview</h3>
            <ResponsiveContainer width="100%" height={400}>
              <RadarChart data={subjectData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="subject" />
                <PolarRadiusAxis domain={[0, 100]} />
                <Radar name="Mastery %" dataKey="mastery" stroke="#3B82F6" fill="#3B82F6" fillOpacity={0.6} />
                <Tooltip />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-8">
          {/* Progress Over Time */}
          {progressData.length > 0 && (
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-xl font-bold text-gray-800 mb-4">Progress Over Time</h3>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={progressData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis domain={[0, 100]} />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="accuracy" stroke="#10B981" strokeWidth={2} name="Accuracy %" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}

          {/* Accuracy by Difficulty */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4">Performance by Difficulty</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={difficultyData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="level" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="correct" fill="#10B981" name="Correct" />
                <Bar dataKey="total" fill="#EF4444" name="Total" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Quiz History Table */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-xl font-bold text-gray-800 mb-4">Complete Quiz History</h3>
          {data.quiz_history && data.quiz_history.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700">Date</th>
                    <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700">Subject</th>
                    <th className="px-4 py-3 text-center text-sm font-semibold text-gray-700">Questions</th>
                    <th className="px-4 py-3 text-center text-sm font-semibold text-gray-700">Correct</th>
                    <th className="px-4 py-3 text-center text-sm font-semibold text-gray-700">Accuracy</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {data.quiz_history.map((session, i) => (
                    <tr key={i} className="hover:bg-gray-50">
                      <td className="px-4 py-3 text-sm text-gray-700">
                        {new Date(session.completed_at).toLocaleString()}
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-700">
                        {session.subject ? session.subject.replace(/_/g, ' ') : 'Assessment'}
                      </td>
                      <td className="px-4 py-3 text-center text-sm text-gray-700">
                        {session.questions_answered}
                      </td>
                      <td className="px-4 py-3 text-center text-sm font-semibold text-green-600">
                        {session.correct_answers}
                      </td>
                      <td className="px-4 py-3 text-center text-sm font-semibold text-blue-600">
                        {((session.correct_answers / session.questions_answered) * 100).toFixed(0)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              No quiz history yet. Complete some quizzes to see your progress!
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Analytics;
