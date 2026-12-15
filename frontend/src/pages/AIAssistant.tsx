
import { useEffect, useState } from 'react'
import {
  getConversations,
  createConversation,
  getMessages,
  sendMessage,
  generatePlan,
  getPlans,
  performPlanAction,
  getActionLogs,
  type AIConversation,
  type AIMessage,
  type AIPlan,
  type AIActionLog,
} from '../services/ai'

function AIAssistant() {
  const token = localStorage.getItem('accessToken') || ''

  const [conversations, setConversations] = useState<AIConversation[]>([])
  const [messages, setMessages] = useState<AIMessage[]>([])
  const [plans, setPlans] = useState<AIPlan[]>([])
  const [logs, setLogs] = useState<AIActionLog[]>([])
  const [activeId, setActiveId] = useState<number | null>(null)
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [planLoading, setPlanLoading] = useState(false)
  const [error, setError] = useState('')
  const [activeTab, setActiveTab] = useState<'plans' | 'logs'>('plans')

  const loadConversations = async () => {
    try {
      const data = await getConversations(token)
      setConversations(data)
    } catch {
      setError('Conversations could not be loaded.')
    }
  }

  const loadPlans = async () => {
    try {
      const data = await getPlans(token)
      setPlans(data)
    } catch {
      setError('Plans could not be loaded.')
    }
  }

  const loadLogs = async () => {
    try {
      const data = await getActionLogs(token)
      setLogs(data)
    } catch {
      setError('Action logs could not be loaded.')
    }
  }

  const loadMessages = async (id: number) => {
    setActiveId(id)
    setMessages([])
    setError('')

    try {
      const data = await getMessages(token, id)
      setMessages(data)
    } catch {
      setError('Messages could not be loaded.')
    }
  }

  const newConversation = async () => {
    setLoading(true)
    setError('')

    try {
      const conversation = await createConversation(
        token,
        'New conversation'
      )

      setConversations((prev) => [conversation, ...prev])
      setActiveId(conversation.id)
      setMessages([])
    } catch {
      setError('Could not create conversation.')
    } finally {
      setLoading(false)
    }
  }

  const handleSend = async () => {
    if (!message.trim() || !activeId || loading) return

    const content = message.trim()
    setMessage('')
    setLoading(true)
    setError('')

    try {
      const data = await sendMessage(token, activeId, content)

      setMessages((prev) => [
        ...prev,
        data.user_message,
        data.assistant_message,
      ])

      await loadConversations()
    } catch {
      setMessage(content)
      setError('Could not send message. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleGeneratePlan = async () => {
    if (!activeId || planLoading) return

    setPlanLoading(true)
    setError('')

    try {
      await generatePlan(token, activeId)
      await loadPlans()
      setActiveTab('plans')
    } catch (err: any) {
        console.error('GENERATE PLAN ERROR:', err.response?.data)
        setError(JSON.stringify(err.response?.data))
    } finally {
        setPlanLoading(false)
    }
  }

  const handlePlanAction = async (
    planId: number,
    action: 'approve' | 'reject' | 'execute'
  ) => {
    setError('')

    try {
      await performPlanAction(token, planId, action)
      await loadPlans()
      await loadLogs()
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
        `Could not ${action} this plan.`
      )
    }
  }

  useEffect(() => {
    if (!token) {
      setError('Please log in first.')
      return
    }

    loadConversations()
    loadPlans()
    loadLogs()
  }, [])

  const statusStyle = (status: string) => {
    switch (status) {
      case 'APPROVED':
        return 'bg-blue-500/20 text-blue-400'
      case 'REJECTED':
        return 'bg-red-500/20 text-red-400'
      case 'EXECUTED':
        return 'bg-green-500/20 text-green-400'
      case 'SUCCESS':
        return 'bg-green-500/20 text-green-400'
      case 'FAILED':
        return 'bg-red-500/20 text-red-400'
      default:
        return 'bg-yellow-500/20 text-yellow-400'
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white flex">
      {/* Sidebar */}
      <aside className="w-72 shrink-0 bg-slate-900 p-5 border-r border-slate-800">
        <h2 className="text-xl font-bold mb-6">🤖 AI Assistant</h2>

        <button
          onClick={newConversation}
          disabled={loading}
          className="w-full bg-blue-600 hover:bg-blue-700 disabled:opacity-50 py-3 rounded-xl mb-6"
        >
          + New conversation
        </button>

        <h3 className="text-xs uppercase text-slate-500 mb-3">
          Your conversations
        </h3>

        <div className="space-y-2">
          {conversations.map((conversation) => (
            <button
              key={conversation.id}
              onClick={() => loadMessages(conversation.id)}
              className={`w-full text-left p-3 rounded-xl text-sm ${
                activeId === conversation.id
                  ? 'bg-slate-700 text-white'
                  : 'text-slate-400 hover:bg-slate-800'
              }`}
            >
              {conversation.title}
            </button>
          ))}
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 min-w-0 p-6">
        <header className="mb-6 flex items-center justify-between">
        <div>
            <h1 className="text-2xl font-bold">TaskFlow AI</h1>
            <p className="text-slate-400 text-sm">
            Your intelligent productivity assistant
            </p>
        </div>

        <button
            onClick={() => window.location.href = '/dashboard'}
            className="bg-slate-800 hover:bg-slate-700 border border-slate-700 px-5 py-3 rounded-xl text-sm transition"
        >
            ← Back to Dashboard
        </button>
        </header>

        <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
          {/* Chat */}
          <section className="xl:col-span-2 flex flex-col min-h-[650px]">
            <div className="flex-1 overflow-y-auto bg-slate-900 rounded-2xl p-6 mb-5 space-y-4 max-h-[650px]">
              {!activeId && (
                <div className="text-center text-slate-400 mt-20">
                  <p className="text-4xl mb-4">🤖</p>
                  <p className="text-lg text-white">
                    Welcome to TaskFlow AI
                  </p>
                  <p>Create a conversation to get started.</p>
                </div>
              )}

              {messages.map((item) => (
                <div
                  key={item.id}
                  className={`max-w-2xl p-4 rounded-2xl ${
                    item.role === 'USER'
                      ? 'ml-auto bg-blue-600'
                      : 'mr-auto bg-slate-800'
                  }`}
                >
                  <p className="text-xs opacity-60 mb-2">
                    {item.role === 'USER' ? 'You' : 'AI Assistant'}
                  </p>
                  <p className="whitespace-pre-wrap">{item.content}</p>
                </div>
              ))}

              {loading && (
                <p className="text-slate-400 text-sm">
                  AI is thinking...
                </p>
              )}
            </div>

            {error && (
              <p className="text-red-400 text-sm mb-3">{error}</p>
            )}

            <div className="flex gap-3">
              <input
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault()
                    handleSend()
                  }
                }}
                disabled={!activeId || loading}
                placeholder={
                  activeId
                    ? 'Ask your AI assistant...'
                    : 'Create a conversation first'
                }
                className="flex-1 min-w-0 bg-slate-800 border border-slate-700 rounded-xl px-5 py-4 outline-none focus:border-blue-500 disabled:opacity-50"
              />

              <button
                onClick={handleSend}
                disabled={!activeId || !message.trim() || loading}
                className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 px-6 rounded-xl"
              >
                Send
              </button>
            </div>

            <button
              onClick={handleGeneratePlan}
              disabled={!activeId || planLoading || loading}
              className="mt-3 w-full bg-purple-600 hover:bg-purple-700 disabled:opacity-50 py-3 rounded-xl font-medium"
            >
              {planLoading ? 'Generating plan...' : '✨ Generate Plan'}
            </button>
          </section>

          {/* Plan management */}
          <section className="bg-slate-900 rounded-2xl p-5 min-h-[650px]">
            <div className="flex gap-2 mb-6">
              <button
                onClick={() => setActiveTab('plans')}
                className={`flex-1 py-2 rounded-lg text-sm ${
                  activeTab === 'plans'
                    ? 'bg-blue-600 text-white'
                    : 'bg-slate-800 text-slate-400'
                }`}
              >
                AI Plans ({plans.length})
              </button>

              <button
                onClick={() => setActiveTab('logs')}
                className={`flex-1 py-2 rounded-lg text-sm ${
                  activeTab === 'logs'
                    ? 'bg-blue-600 text-white'
                    : 'bg-slate-800 text-slate-400'
                }`}
              >
                Logs ({logs.length})
              </button>
            </div>

            {activeTab === 'plans' && (
              <div className="space-y-4">
                {plans.length === 0 && (
                  <p className="text-slate-500 text-sm text-center py-10">
                    No plans generated yet.
                  </p>
                )}

                {plans.map((plan) => (
                  <div
                    key={plan.id}
                    className="bg-slate-800 rounded-xl p-4"
                  >
                    <div className="flex justify-between items-start gap-2 mb-3">
                      <h3 className="font-semibold">{plan.title}</h3>
                      <span className={`text-xs px-2 py-1 rounded-full ${statusStyle(plan.status)}`}>
                        {plan.status}
                      </span>
                    </div>

                    <p className="text-slate-400 text-sm mb-4">
                      {plan.description}
                    </p>

                    <div className="text-xs text-slate-400 mb-4">
                      {plan.actions.length} action(s)
                    </div>

                    {plan.actions.map((action, index) => (
                      <div
                        key={index}
                        className="bg-slate-900 rounded-lg p-3 mb-2 text-xs"
                      >
                        <p className="text-blue-400 font-semibold">
                          {String(
                            (action as Record<string, unknown>).action_type || 'Action'
                          )}
                        </p>
                        <pre className="text-slate-400 whitespace-pre-wrap break-words mt-2">
                          {JSON.stringify(action, null, 2)}
                        </pre>
                      </div>
                    ))}

                    {plan.status === 'PENDING' && (
                      <div className="flex gap-2 mt-4">
                        <button
                          onClick={() => handlePlanAction(plan.id, 'approve')}
                          className="flex-1 bg-blue-600 hover:bg-blue-700 py-2 rounded-lg text-xs"
                        >
                          Approve
                        </button>

                        <button
                          onClick={() => handlePlanAction(plan.id, 'reject')}
                          className="flex-1 bg-red-600 hover:bg-red-700 py-2 rounded-lg text-xs"
                        >
                          Reject
                        </button>
                      </div>
                    )}

                    {plan.status === 'APPROVED' && (
                      <button
                        onClick={() => handlePlanAction(plan.id, 'execute')}
                        className="w-full bg-green-600 hover:bg-green-700 py-2 rounded-lg text-xs mt-4"
                      >
                        Execute Plan
                      </button>
                    )}
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'logs' && (
              <div className="space-y-3">
                {logs.length === 0 && (
                  <p className="text-slate-500 text-sm text-center py-10">
                    No action logs yet.
                  </p>
                )}

                {logs.map((log) => (
                  <div
                    key={log.id}
                    className="bg-slate-800 rounded-xl p-4"
                  >
                    <div className="flex justify-between items-center gap-2 mb-2">
                      <span className="text-sm font-semibold">
                        {log.action_type}
                      </span>
                      <span className={`text-xs px-2 py-1 rounded-full ${statusStyle(log.status)}`}>
                        {log.status}
                      </span>
                    </div>

                    <p className="text-xs text-slate-400 break-words">
                      {log.error_message || 'Action processed.'}
                    </p>

                    <p className="text-xs text-slate-500 mt-2">
                      {new Date(log.created_at).toLocaleString()}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>
      </main>
    </div>
  )
}

export default AIAssistant
