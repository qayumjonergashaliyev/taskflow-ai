import { useEffect, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  getAttachments,
  uploadAttachment,
  deleteAttachment,
  type Attachment,
} from '../services/attachments'

export default function TaskAttachments() {
  const { id } = useParams()
  const taskId = Number(id)
  const token = localStorage.getItem('accessToken') || ''
  const inputRef = useRef<HTMLInputElement>(null)

  const [attachments, setAttachments] = useState<Attachment[]>([])
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const [dragging, setDragging] = useState(false)

  const loadAttachments = async () => {
    try {
      setError('')
      const data = await getAttachments(token, taskId)
      setAttachments(data)
    } catch {
      setError('Could not load attachments.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAttachments()
  }, [taskId])

  const selectFile = (selectedFile?: File) => {
    if (selectedFile) {
      setFile(selectedFile)
      setError('')
    }
  }

  const handleUpload = async () => {
    if (!file) return

    setUploading(true)
    setError('')

    try {
      await uploadAttachment(token, taskId, file)
      setFile(null)
      if (inputRef.current) inputRef.current.value = ''
      await loadAttachments()
    } catch {
      setError('File upload failed. Please try again.')
    } finally {
      setUploading(false)
    }
  }

  const handleDelete = async (attachmentId: number) => {
    if (!window.confirm('Are you sure you want to delete this file?')) return

    try {
      await deleteAttachment(token, attachmentId)
      await loadAttachments()
    } catch {
      setError('Could not delete the file.')
    }
  }

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  const getFileIcon = (name: string) => {
    const extension = name.split('.').pop()?.toLowerCase()

    if (extension === 'pdf') return '📕'
    if (['png', 'jpg', 'jpeg', 'gif', 'webp'].includes(extension || '')) return '🖼️'
    if (['doc', 'docx'].includes(extension || '')) return '📘'
    if (['xls', 'xlsx', 'csv'].includes(extension || '')) return '📊'
    if (['zip', 'rar'].includes(extension || '')) return '📦'

    return '📄'
  }

  const getFileUrl = (fileUrl: string) => {
    if (fileUrl.startsWith('http')) return fileUrl
    return `http://127.0.0.1:8000${fileUrl.startsWith('/') ? '' : '/'}${fileUrl}`
  }

  return (
    <div className="min-h-screen bg-slate-50 px-4 py-8 sm:px-8">
      <div className="mx-auto max-w-5xl">

        <Link
          to="/tasks"
          className="mb-6 inline-flex items-center gap-2 text-sm font-medium text-slate-500 hover:text-blue-600"
        >
          ← Back to Tasks
        </Link>

        <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="mb-2 text-sm font-medium text-blue-600">
              TASK MANAGEMENT
            </div>
            <h1 className="text-3xl font-bold tracking-tight text-slate-900">
              Attachments
            </h1>
            <p className="mt-2 text-sm text-slate-500">
              Manage and share files related to this task.
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white px-5 py-3 shadow-sm">
            <p className="text-xs text-slate-500">Total files</p>
            <p className="text-2xl font-bold text-slate-900">
              {attachments.length}
            </p>
          </div>
        </div>

        <div className="mb-8 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="mb-1 text-lg font-semibold text-slate-900">
            Upload a file
          </h2>
          <p className="mb-5 text-sm text-slate-500">
            Select a file or drag and drop it here.
          </p>

          <div
            onDragOver={(e) => {
              e.preventDefault()
              setDragging(true)
            }}
            onDragLeave={() => setDragging(false)}
            onDrop={(e) => {
              e.preventDefault()
              setDragging(false)
              selectFile(e.dataTransfer.files[0])
            }}
            onClick={() => inputRef.current?.click()}
            className={`cursor-pointer rounded-xl border-2 border-dashed p-10 text-center transition ${
              dragging
                ? 'border-blue-500 bg-blue-50'
                : 'border-slate-300 bg-slate-50 hover:border-blue-400 hover:bg-blue-50'
            }`}
          >
            <div className="mb-3 text-4xl">☁️</div>
            <p className="font-semibold text-slate-700">
              Click to browse or drag and drop
            </p>
            <p className="mt-2 text-xs text-slate-400">
              Choose a file from your device
            </p>

            <input
              ref={inputRef}
              type="file"
              className="hidden"
              onChange={(e) => selectFile(e.target.files?.[0])}
            />
          </div>

          {file && (
            <div className="mt-4 flex flex-wrap items-center justify-between gap-3 rounded-lg bg-blue-50 p-4">
              <div className="flex items-center gap-3">
                <span className="text-2xl">{getFileIcon(file.name)}</span>
                <div>
                  <p className="text-sm font-semibold text-slate-800">
                    {file.name}
                  </p>
                  <p className="text-xs text-slate-500">
                    {formatSize(file.size)}
                  </p>
                </div>
              </div>

              <button
                onClick={handleUpload}
                disabled={uploading}
                className="rounded-lg bg-blue-600 px-5 py-2 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
              >
                {uploading ? 'Uploading...' : 'Upload file'}
              </button>
            </div>
          )}

          {error && (
            <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-600">
              {error}
            </p>
          )}
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-5 flex items-center justify-between">
            <div>
              <h2 className="text-lg font-semibold text-slate-900">
                Uploaded files
              </h2>
              <p className="mt-1 text-sm text-slate-500">
                All files attached to this task.
              </p>
            </div>
          </div>

          {loading ? (
            <p className="py-10 text-center text-sm text-slate-500">
              Loading attachments...
            </p>
          ) : attachments.length === 0 ? (
            <div className="py-12 text-center">
              <div className="mb-3 text-5xl">📂</div>
              <h3 className="font-semibold text-slate-700">
                No attachments yet
              </h3>
              <p className="mt-2 text-sm text-slate-500">
                Upload your first file to get started.
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {attachments.map((attachment) => (
                <div
                  key={attachment.id}
                  className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 p-4 transition hover:border-blue-200 hover:bg-slate-50"
                >
                  <div className="flex min-w-0 items-center gap-4">
                    <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-slate-100 text-2xl">
                      {getFileIcon(attachment.original_name)}
                    </div>

                    <div className="min-w-0">
                      <a
                        href={getFileUrl(attachment.file)}
                        target="_blank"
                        rel="noreferrer"
                        className="break-all font-semibold text-slate-800 hover:text-blue-600"
                      >
                        {attachment.original_name}
                      </a>

                      <div className="mt-1 flex flex-wrap gap-2 text-xs text-slate-500">
                        <span>{formatSize(attachment.file_size)}</span>
                        <span>•</span>
                        <span>{attachment.uploaded_by_username}</span>
                        <span>•</span>
                        <span>
                          {new Date(attachment.created_at).toLocaleDateString()}
                        </span>
                      </div>
                    </div>
                  </div>

                  <div className="flex shrink-0 items-center gap-3">
                    <a
                      href={getFileUrl(attachment.file)}
                      target="_blank"
                      rel="noreferrer"
                      className="rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100"
                    >
                      Open
                    </a>

                    <button
                      onClick={() => handleDelete(attachment.id)}
                      className="rounded-lg px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

      </div>
    </div>
  )
}
