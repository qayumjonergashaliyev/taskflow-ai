import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  getComments,
  createComment,
  updateComment,
  deleteComment,
  type Comment,
} from '../services/comments'

export default function Comments() {
  const { id } = useParams()
  const taskId = Number(id)

  const [comments, setComments] = useState<Comment[]>([])
  const [content, setContent] = useState('')
  const [editingId, setEditingId] = useState<number | null>(null)
  const [editContent, setEditContent] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  const token = localStorage.getItem('accessToken')

  const loadComments = async () => {
    if (!token || !taskId) {
      setError('Invalid task or login session.')
      setLoading(false)
      return
    }

    try {
      const data = await getComments(token, taskId)
      setComments(Array.isArray(data) ? data : data.results || [])
      setError('')
    } catch {
      setError('Failed to load comments.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadComments()
  }, [id])

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!token || !content.trim()) return

    setSaving(true)
    setError('')

    try {
      await createComment(token, {
        task: taskId,
        content: content.trim(),
      })

      setContent('')
      await loadComments()
    } catch (err: any) {
      setError(
        err.response?.data?.content?.[0] ||
        err.response?.data?.detail ||
        'Failed to create comment.'
      )
    } finally {
      setSaving(false)
    }
  }

  const handleUpdate = async (commentId: number) => {
    if (!token || !editContent.trim()) return

    try {
      await updateComment(token, commentId, editContent.trim())
      setEditingId(null)
      setEditContent('')
      await loadComments()
    } catch {
      setError('Failed to update comment.')
    }
  }

  const handleDelete = async (commentId: number) => {
    if (!token || !window.confirm('Delete this comment?')) return

    try {
      await deleteComment(token, commentId)
      await loadComments()
    } catch {
      setError('Failed to delete comment.')
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white p-8">
      <div className="max-w-4xl mx-auto">

        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold">Task Comments</h1>
            <p className="text-slate-400 mt-2">
              Discussion for Task #{taskId}
            </p>
          </div>

          <Link
            to="/tasks"
            className="text-indigo-400 hover:text-indigo-300"
          >
            Back to Tasks
          </Link>
        </div>

        <form
          onSubmit={handleCreate}
          className="bg-slate-900 border border-slate-800 rounded-xl p-6 mb-8"
        >
          <h2 className="text-lg font-semibold mb-4">
            Write a comment
          </h2>

          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="Share your thoughts..."
            maxLength={5000}
            rows={4}
            required
            className="w-full bg-slate-800 border border-slate-700 rounded-lg p-4 outline-none focus:border-indigo-500"
          />

          <div className="flex justify-between items-center mt-3">
            <span className="text-xs text-slate-500">
              {content.length}/5000
            </span>

            <button
              type="submit"
              disabled={saving || !content.trim()}
              className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 px-5 py-3 rounded-lg"
            >
              {saving ? 'Posting...' : 'Post Comment'}
            </button>
          </div>
        </form>

        {error && (
          <p className="text-red-400 mb-4">{error}</p>
        )}

        <div className="space-y-4">
          <h2 className="text-xl font-semibold">
            Comments ({comments.length})
          </h2>

          {loading ? (
            <p className="text-slate-400">Loading comments...</p>
          ) : comments.length === 0 ? (
            <div className="bg-slate-900 rounded-xl p-8 text-center">
              <p className="text-slate-400">
                No comments yet. Start the discussion!
              </p>
            </div>
          ) : (
            comments.map((comment) => (
              <div
                key={comment.id}
                className="bg-slate-900 border border-slate-800 rounded-xl p-5"
              >
                <div className="flex justify-between mb-4">
                  <div>
                    <p className="font-semibold">
                      {comment.author_username}
                    </p>
                    <p className="text-xs text-slate-500 mt-1">
                      {new Date(comment.created_at).toLocaleString()}
                    </p>
                  </div>
                </div>

                {editingId === comment.id ? (
                  <div>
                    <textarea
                      value={editContent}
                      onChange={(e) => setEditContent(e.target.value)}
                      maxLength={5000}
                      className="w-full bg-slate-800 rounded-lg p-3"
                    />

                    <div className="flex gap-4 mt-3">
                      <button
                        onClick={() => handleUpdate(comment.id)}
                        className="text-green-400"
                      >
                        Save
                      </button>
                      <button
                        onClick={() => setEditingId(null)}
                        className="text-slate-400"
                      >
                        Cancel
                      </button>
                    </div>
                  </div>
                ) : (
                  <>
                    <p className="text-slate-300 whitespace-pre-wrap">
                      {comment.content}
                    </p>

                    <div className="flex gap-4 mt-4 text-sm">
                      <button
                        onClick={() => {
                          setEditingId(comment.id)
                          setEditContent(comment.content)
                        }}
                        className="text-indigo-400"
                      >
                        Edit
                      </button>

                      <button
                        onClick={() => handleDelete(comment.id)}
                        className="text-red-400"
                      >
                        Delete
                      </button>
                    </div>
                  </>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}
