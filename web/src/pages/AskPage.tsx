import { useState } from 'react'
import { useAskQuestion } from '../hooks/useCountries'

export function AskPage() {
  const [question, setQuestion] = useState('')
  const { mutate: ask, data: response, isPending, error } = useAskQuestion()

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (question.trim()) {
      ask({ question })
    }
  }

  const exampleQuestions = [
    "What is the capital of Japan?",
    "Which countries are members of NATO?",
    "What languages are spoken in India?",
    "Which European countries have a monarchy?",
  ]

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-3xl font-bold mb-4">Ask WorldWise AI</h1>
      <p className="text-gray-600 mb-6">
        Ask any question about countries and I'll help you find the answer.
      </p>

      <form onSubmit={handleSubmit} className="mb-6">
        <div className="flex gap-2">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about countries..."
            className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
          <button
            type="submit"
            disabled={isPending || !question.trim()}
            className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isPending ? 'Thinking...' : 'Ask'}
          </button>
        </div>
      </form>

      {response && (
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="prose max-w-none">
            <p>{response.answer}</p>
          </div>
          <div className="mt-4 flex items-center gap-4 text-sm text-gray-500">
            <span>Confidence: {Math.round(response.confidence * 100)}%</span>
            <span>Sources: {response.sources.join(', ')}</span>
          </div>
        </div>
      )}

      {error && (
        <div className="bg-red-50 text-red-700 rounded-lg p-4 mb-6">
          <p className="font-semibold mb-2">Failed to get answer</p>
          <p className="text-sm">
            {(() => {
              const err = error as any
              if (err?.response?.status === 503) {
                return "AI service is not configured. Please set ANTHROPIC_API_KEY in your .env file to use the AI assistant."
              }
              if (err?.response?.data?.detail) {
                return err.response.data.detail
              }
              return "Please make sure the backend API is running and the AI service is configured."
            })()}
          </p>
          <p className="text-sm mt-2 text-red-600">
            Note: The AI assistant requires an Anthropic API key. Other features work without it.
          </p>
        </div>
      )}

      <div className="bg-gray-50 rounded-lg p-4">
        <h3 className="font-semibold mb-3">Try these questions:</h3>
        <div className="flex flex-wrap gap-2">
          {exampleQuestions.map((q) => (
            <button
              key={q}
              onClick={() => setQuestion(q)}
              className="px-3 py-1 bg-white border rounded-full text-sm hover:bg-gray-100"
            >
              {q}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
