import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { assessmentAPI } from '../../services/api';
import useAuthStore from '../../store/useAuthStore';

const InitialAssessment = () => {
  const navigate = useNavigate();
  const setNeedsAssessment = useAuthStore((state) => state.setNeedsAssessment);
  const [question, setQuestion] = useState(null);
  const [progress, setProgress] = useState({ current: 0, total: 30 });
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [loading, setLoading] = useState(false);
  const [startTime, setStartTime] = useState(Date.now());

  useEffect(() => {
    startAssessment();
  }, []);

  const startAssessment = async () => {
    try {
      await assessmentAPI.start();
      loadNextQuestion();
    } catch (error) {
      console.error('Failed to start assessment:', error);
    }
  };

  const loadNextQuestion = async () => {
    setLoading(true);
    try {
      const res = await assessmentAPI.next();
      if (res.data.completed) {
        completeAssessment();
      } else {
        setQuestion(res.data.question);
        setProgress(res.data.progress);
        setSelectedAnswer(null);
        setStartTime(Date.now());
      }
    } catch (error) {
      console.error('Failed to load question:', error);
    }
    setLoading(false);
  };

  const handleSubmit = async () => {
    if (selectedAnswer === null) return;
    
    setLoading(true);
    const timeTaken = Math.floor((Date.now() - startTime) / 1000);
    
    try {
      const res = await assessmentAPI.submit(selectedAnswer, timeTaken);
      if (res.data.completed) {
        completeAssessment();
      } else {
        loadNextQuestion();
      }
    } catch (error) {
      console.error('Failed to submit answer:', error);
    }
    setLoading(false);
  };

  const completeAssessment = async () => {
    try {
      await assessmentAPI.complete();
      setNeedsAssessment(false);
      navigate('/dashboard');
    } catch (error) {
      console.error('Failed to complete assessment:', error);
    }
  };

  if (!question) {
    return <div className="min-h-screen flex items-center justify-center">
      <div className="text-xl text-gray-600">Loading assessment...</div>
    </div>;
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-3xl mx-auto px-4">
        <div className="bg-white rounded-lg shadow-lg p-8">
          {/* Progress */}
          <div className="mb-6">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span>Initial Assessment</span>
              <span>Question {progress.current} of {progress.total}</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-blue-600 h-2 rounded-full transition-all"
                style={{ width: `${(progress.current / progress.total) * 100}%` }}
              />
            </div>
          </div>

          {/* Question */}
          <div className="mb-8">
            <p className="text-sm text-gray-500 mb-2">{question.subject}</p>
            <h2 className="text-2xl font-semibold text-gray-800 mb-6">{question.question_text}</h2>

            <div className="space-y-3">
              {question.options.map((option, index) => (
                <button
                  key={index}
                  onClick={() => setSelectedAnswer(index)}
                  className={`w-full text-left p-4 rounded-lg border-2 transition ${
                    selectedAnswer === index
                      ? 'border-blue-500 bg-blue-50'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <span className="font-medium mr-3">{String.fromCharCode(65 + index)}.</span>
                  {option}
                </button>
              ))}
            </div>
          </div>

          {/* Submit Button */}
          <button
            onClick={handleSubmit}
            disabled={selectedAnswer === null || loading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 rounded-lg transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? 'Submitting...' : 'Next Question →'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default InitialAssessment;
