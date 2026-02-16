import React, { useEffect, useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { recommendationsAPI } from '../../services/api';

const Recommendations = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const summary = location.state?.summary;
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadRecommendations();
  }, []);

  const loadRecommendations = async () => {
    try {
      const res = await recommendationsAPI.get();
      setRecommendations(res.data.weak_topics || []);
    } catch (error) {
      console.error('Failed to load recommendations:', error);
    }
    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4">
        {/* Quiz Summary */}
        {summary && (
          <div className="bg-white rounded-lg shadow-lg p-8 mb-6">
            <h1 className="text-3xl font-bold text-gray-800 mb-6">🎉 Quiz Complete!</h1>
            <div className="grid grid-cols-3 gap-4 mb-6">
              <div className="text-center">
                <div className="text-3xl font-bold text-blue-600">{summary.questions_answered}</div>
                <div className="text-sm text-gray-600">Questions</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-green-600">{summary.correct_answers}</div>
                <div className="text-sm text-gray-600">Correct</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-purple-600">{summary.accuracy}</div>
                <div className="text-sm text-gray-600">Accuracy</div>
              </div>
            </div>
          </div>
        )}

        {/* Recommendations */}
        <div className="bg-white rounded-lg shadow-lg p-8">
          <h2 className="text-2xl font-bold text-gray-800 mb-6">📚 Recommended Focus Areas</h2>

          {loading ? (
            <div className="text-center py-8 text-gray-600">Loading recommendations...</div>
          ) : recommendations.length === 0 ? (
            <div className="text-center py-8">
              <p className="text-gray-600 mb-4">Great job! No weak areas detected.</p>
              <button 
                onClick={() => navigate('/dashboard')}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
              >
                Back to Dashboard
              </button>
            </div>
          ) : (
            <div className="space-y-6">
              {recommendations.map((rec, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-6">
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <h3 className="text-lg font-semibold text-gray-800">{rec.topic}</h3>
                      <p className="text-sm text-gray-500">{rec.subject}</p>
                    </div>
                    <div className="text-right">
                      <div className="text-2xl font-bold text-red-600">{(rec.mastery_level * 100).toFixed(0)}%</div>
                      <div className="text-xs text-gray-500">Current Mastery</div>
                    </div>
                  </div>

                  {rec.content && rec.content.length > 0 && (
                    <div>
                      <p className="text-sm font-medium text-gray-700 mb-2">Recommended Resources:</p>
                      <div className="space-y-2">
                        {rec.content.map((item, idx) => (
                          <div key={idx} className="flex items-center gap-3 text-sm">
                            <span className="px-2 py-1 bg-blue-100 text-blue-700 rounded text-xs">{item.type}</span>
                            <span className="text-gray-700">{item.title}</span>
                            {item.duration && <span className="text-gray-500">• {item.duration}min</span>}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          <div className="mt-8 flex gap-4">
            <button 
              onClick={() => navigate('/dashboard')}
              className="flex-1 px-6 py-3 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 font-semibold"
            >
              Back to Dashboard
            </button>
            <button 
              onClick={() => navigate('/quiz')}
              className="flex-1 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-semibold"
            >
              Practice More
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Recommendations;
