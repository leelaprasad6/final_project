import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { quizAPI } from '../../services/api';

const AdaptiveQuiz = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const subject = location.state?.subject || 'General';
  
  const [question, setQuestion] = useState(null);
  const [progress, setProgress] = useState({ current: 0, total: 25 });
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [feedback, setFeedback] = useState(null);
  const [loading, setLoading] = useState(false);
  const [startTime, setStartTime] = useState(Date.now());

  useEffect(() => {
    startQuiz();
  }, []);

  const startQuiz = async () => {
    try {
      await quizAPI.start(subject);
      loadNextQuestion();
    } catch (error) {
      console.error('Failed to start quiz:', error);
    }
  };

  const loadNextQuestion = async () => {
    setLoading(true);
    setFeedback(null);
    setSelectedAnswer(null);
    
    try {
      const res = await quizAPI.next();
      if (res.data.completed) {
        endQuiz();
      } else {
        setQuestion(res.data.question);
        setProgress(res.data.progress);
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
      const res = await quizAPI.submit(selectedAnswer, timeTaken);
      setFeedback(res.data);
    } catch (error) {
      console.error('Failed to submit answer:', error);
    }
    setLoading(false);
  };

  const endQuiz = async () => {
    try {
      const res = await quizAPI.end();
      navigate('/recommendations', { state: { summary: res.data.summary, weakTopics: res.data.weak_topics } });
    } catch (error) {
      console.error('Failed to end quiz:', error);
    }
  };

  if (!question) {
    return <div className="min-h-screen flex items-center justify-center">
      <div className="text-xl text-gray-600">Loading quiz...</div>
    </div>;
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-3xl mx-auto px-4">
        <div className="bg-white rounded-lg shadow-lg p-8">
          {/* Progress */}
          <div className="mb-6">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span>{question.subject}</span>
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
            <div className="flex items-center gap-2 mb-2">
              <p className="text-sm text-gray-500">{question.topic}</p>
              <span className="text-xs bg-gray-100 px-2 py-1 rounded">
                {'⭐'.repeat(question.difficulty_level)}
              </span>
            </div>
            <h2 className="text-2xl font-semibold text-gray-800 mb-6">{question.question_text}</h2>

            <div className="space-y-3">
              {question.options.map((option, index) => {
                let className = 'w-full text-left p-4 rounded-lg border-2 transition ';
                if (feedback) {
                  if (index === feedback.correct_answer) {
                    className += 'border-green-500 bg-green-50';
                  } else if (index === selectedAnswer) {
                    className += 'border-red-500 bg-red-50';
                  } else {
                    className += 'border-gray-200';
                  }
                } else {
                  className += selectedAnswer === index
                    ? 'border-blue-500 bg-blue-50'
                    : 'border-gray-200 hover:border-gray-300';
                }

                return (
                  <button
                    key={index}
                    onClick={() => !feedback && setSelectedAnswer(index)}
                    disabled={feedback !== null}
                    className={className}
                  >
                    <span className="font-medium mr-3">{String.fromCharCode(65 + index)}.</span>
                    {option}
                  </button>
                );
              })}
            </div>

            {/* Feedback */}
            {feedback && (
              <div className={`mt-6 p-4 rounded-lg ${feedback.is_correct ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'}`}>
                <p className={`font-semibold mb-2 ${feedback.is_correct ? 'text-green-800' : 'text-red-800'}`}>
                  {feedback.is_correct ? '✓ Correct!' : '✗ Incorrect'}
                </p>
                {feedback.explanation && <p className="text-sm text-gray-700">{feedback.explanation}</p>}
              </div>
            )}
          </div>

          {/* Action Button */}
          <button
            onClick={feedback ? loadNextQuestion : handleSubmit}
            disabled={selectedAnswer === null || loading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 rounded-lg transition disabled:opacity-50"
          >
            {loading ? 'Loading...' : feedback ? 'Next Question →' : 'Submit Answer'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default AdaptiveQuiz;
