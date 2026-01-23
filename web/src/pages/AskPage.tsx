import { useState, useRef, useEffect } from 'react'
import { useAskQuestion } from '../hooks/useCountries'
import type { ConversationMessage } from '../lib/api'

interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  duration?: number // ms for AI responses
  confidence?: number
  sources?: string[]
}

export function AskPage() {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [startTime, setStartTime] = useState<number | null>(null)
  const chatEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)
  
  const { mutate: ask, isPending, error } = useAskQuestion()

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Focus input after response
  useEffect(() => {
    if (!isPending) {
      inputRef.current?.focus()
    }
  }, [isPending])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!question.trim() || isPending) return

    const userMessage: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: question.trim(),
      timestamp: new Date(),
    }

    // Capture start time locally (React state won't be available immediately in callbacks)
    const requestStartTime = Date.now()
    setMessages(prev => [...prev, userMessage])
    setStartTime(requestStartTime)

    // Build conversation history for context (exclude current question)
    const conversationHistory: ConversationMessage[] = messages.map(msg => ({
      role: msg.role,
      content: msg.content,
    }))

    ask(
      { 
        question: question.trim(),
        conversationHistory: conversationHistory.length > 0 ? conversationHistory : undefined,
      },
      {
        onSuccess: (response) => {
          const duration = Date.now() - requestStartTime
          const aiMessage: ChatMessage = {
            id: `ai-${Date.now()}`,
            role: 'assistant',
            content: response.answer,
            timestamp: new Date(),
            duration,
            confidence: response.confidence,
            sources: response.sources,
          }
          setMessages(prev => [...prev, aiMessage])
          setStartTime(null)
        },
        onError: () => {
          setStartTime(null)
        },
      }
    )

    setQuestion('')
  }

  const handleClearChat = () => {
    setMessages([])
  }

  const formatDuration = (ms: number) => {
    if (ms < 1000) return `${ms}ms`
    return `${(ms / 1000).toFixed(1)}s`
  }

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  }

  const exampleQuestions = [
    "What is the capital of Japan?",
    "Which countries are members of NATO?",
    "What languages are spoken in India?",
    "Which European countries have a monarchy?",
  ]

  return (
    <div className="max-w-3xl mx-auto flex flex-col" style={{ minHeight: 'calc(100vh - 10rem)' }}>
      {/* Header */}
      <div className="flex items-center justify-between mb-4 flex-shrink-0">
        <div>
          <h1 className="text-3xl font-bold">Ask WorldWise AI</h1>
          <p className="text-gray-600 text-sm">
            Ask questions about countries - I remember our conversation!
          </p>
        </div>
        {messages.length > 0 && (
          <button
            onClick={handleClearChat}
            className="px-4 py-2 text-sm text-gray-600 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors flex-shrink-0"
          >
            Clear Chat
          </button>
        )}
      </div>

      {/* Chat Area */}
      <div className="flex-1 overflow-y-auto bg-gray-50 rounded-lg p-4 mb-4 space-y-4" style={{ minHeight: '300px' }}>
        {messages.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-6xl mb-4">🌍</div>
            <h3 className="text-lg font-medium text-gray-700 mb-2">Start a conversation</h3>
            <p className="text-gray-500 mb-6">
              Ask me anything about countries, capitals, languages, and more!
            </p>
            <div className="flex flex-wrap justify-center gap-2">
              {exampleQuestions.map((q) => (
                <button
                  key={q}
                  onClick={() => setQuestion(q)}
                  className="px-3 py-1.5 bg-white border rounded-full text-sm hover:bg-primary-50 hover:border-primary-300 transition-colors"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <>
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                    msg.role === 'user'
                      ? 'bg-primary-600 text-white rounded-br-sm'
                      : 'bg-white shadow-sm border rounded-bl-sm'
                  }`}
                >
                  {/* Message content */}
                  <div className={`whitespace-pre-wrap ${msg.role === 'assistant' ? 'prose prose-sm max-w-none' : ''}`}>
                    {msg.content}
                  </div>
                  
                  {/* Message metadata */}
                  <div
                    className={`flex items-center gap-3 mt-2 text-xs ${
                      msg.role === 'user' ? 'text-primary-200' : 'text-gray-400'
                    }`}
                  >
                    <span>{formatTime(msg.timestamp)}</span>
                    {msg.duration !== undefined && (
                      <span className="flex items-center gap-1">
                        <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                        {formatDuration(msg.duration)}
                      </span>
                    )}
                    {msg.confidence !== undefined && (
                      <span>{Math.round(msg.confidence * 100)}% confident</span>
                    )}
                  </div>
                  
                  {/* Sources */}
                  {msg.sources && msg.sources.length > 0 && (
                    <div className="mt-2 flex flex-wrap gap-1">
                      {msg.sources.map((source, i) => (
                        <span
                          key={i}
                          className="px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded"
                        >
                          {source}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
            
            {/* Thinking indicator */}
            {isPending && (
              <div className="flex justify-start">
                <div className="bg-white shadow-sm border rounded-2xl rounded-bl-sm px-4 py-3">
                  <div className="flex items-center gap-2 text-gray-500">
                    <div className="flex gap-1">
                      <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                      <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                      <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                    </div>
                    <span className="text-sm">Thinking...</span>
                    {startTime && (
                      <span className="text-xs text-gray-400">
                        <ElapsedTimer startTime={startTime} />
                      </span>
                    )}
                  </div>
                </div>
              </div>
            )}
            
            <div ref={chatEndRef} />
          </>
        )}
      </div>

      {/* Error display */}
      {error && (
        <div className="bg-red-50 text-red-700 rounded-lg p-3 mb-4 text-sm">
          <p className="font-semibold">Failed to get answer</p>
          <p>
            {(() => {
              const err = error as any
              if (err?.response?.status === 503) {
                return "AI service not configured. Set ANTHROPIC_API_KEY in .env"
              }
              return err?.response?.data?.detail || "Please check the backend is running."
            })()}
          </p>
        </div>
      )}

      {/* Input area */}
      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          ref={inputRef}
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about countries..."
          className="flex-1 px-4 py-3 border rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          disabled={isPending}
        />
        <button
          type="submit"
          disabled={isPending || !question.trim()}
          className="px-6 py-3 bg-primary-600 text-white rounded-xl hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
        >
          {isPending ? 'Asking...' : 'Ask'}
        </button>
      </form>

      {/* Conversation count */}
      {messages.length > 0 && (
        <div className="text-center text-xs text-gray-400 mt-2">
          {messages.filter(m => m.role === 'user').length} questions in this session
        </div>
      )}
    </div>
  )
}

// Elapsed timer component that updates every 100ms while waiting
function ElapsedTimer({ startTime }: { startTime: number }) {
  const [elapsed, setElapsed] = useState(0)

  useEffect(() => {
    const interval = setInterval(() => {
      setElapsed(Date.now() - startTime)
    }, 100)

    return () => clearInterval(interval)
  }, [startTime])

  if (elapsed < 1000) return <span>{elapsed}ms</span>
  return <span>{(elapsed / 1000).toFixed(1)}s</span>
}
