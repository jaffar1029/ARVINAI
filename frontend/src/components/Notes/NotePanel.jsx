import React, { useState, useEffect, useCallback } from 'react'
import { Save, Download, FileText, FileType, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import RichNoteEditor from './RichNoteEditor'
import { noteService } from '../../api/noteService'
import useDebounce from '../../hooks/useDebounce'
import { Button } from '../ui/Button'

const NotePanel = ({ videoId }) => {
  const [content, setContent] = useState({})
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [lastSaved, setLastSaved] = useState(null)
  const [error, setError] = useState(null)

  // Debounce content changes for auto-save
  const debouncedContent = useDebounce(content, 5000)

  // Load note on mount or videoId change
  useEffect(() => {
    const loadNote = async () => {
      if (!videoId) return
      setLoading(true)
      setError(null)
      try {
        const note = await noteService.getNote(videoId)
        if (note) {
          setContent(note.content)
          setLastSaved(new Date(note.updated_at))
        } else {
          setContent({}) // Empty note
        }
      } catch (err) {
        console.error("Failed to load note", err)
        setError("Failed to load note")
      } finally {
        setLoading(false)
      }
    }
    loadNote()
  }, [videoId])

  // Auto-save effect
  useEffect(() => {
    const save = async () => {
      if (!videoId || !debouncedContent || Object.keys(debouncedContent).length === 0) return
      
      // Don't save if loading
      if (loading) return

      setSaving(true)
      try {
        await noteService.saveNote(videoId, debouncedContent)
        setLastSaved(new Date())
        setError(null)
      } catch (err) {
        console.error("Auto-save failed", err)
        setError("Auto-save failed")
      } finally {
        setSaving(false)
      }
    }
    save()
  }, [debouncedContent, videoId])

  const handleManualSave = async () => {
    if (!videoId) return
    setSaving(true)
    try {
      await noteService.saveNote(videoId, content)
      setLastSaved(new Date())
      setError(null)
    } catch (err) {
      console.error("Manual save failed", err)
      setError("Failed to save")
    } finally {
      setSaving(false)
    }
  }

  const handleExportMarkdown = async () => {
    try {
      await noteService.exportMarkdown(videoId, content)
    } catch (err) {
      console.error("Export failed", err)
      // Show toast
    }
  }

  const handleExportPDF = async () => {
    try {
      await noteService.exportPDF(videoId, content)
    } catch (err) {
      console.error("Export failed", err)
      // Show toast
    }
  }

  if (loading) {
    return (
      <div className="h-full flex items-center justify-center text-muted-foreground">
        <Loader2 className="w-6 h-6 animate-spin mr-2" />
        Loading notes...
      </div>
    )
  }

  return (
    <div className="flex flex-col h-full space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          {saving ? (
            <>
              <Loader2 className="w-3 h-3 animate-spin" />
              Saving...
            </>
          ) : error ? (
            <span className="text-destructive flex items-center gap-1">
              <AlertCircle className="w-3 h-3" /> {error}
            </span>
          ) : lastSaved ? (
            <span className="flex items-center gap-1 text-green-500">
              <CheckCircle className="w-3 h-3" /> Saved {lastSaved.toLocaleTimeString()}
            </span>
          ) : (
            <span>Ready to write</span>
          )}
        </div>
        <div className="flex items-center gap-2">
          <Button variant="ghost" size="sm" onClick={handleExportMarkdown} title="Export Markdown">
            <FileText className="w-4 h-4" />
          </Button>
          <Button variant="ghost" size="sm" onClick={handleExportPDF} title="Export PDF">
            <FileType className="w-4 h-4" />
          </Button>
          <Button variant="outline" size="sm" onClick={handleManualSave} disabled={saving}>
            <Save className="w-4 h-4 mr-2" />
            Save
          </Button>
        </div>
      </div>

      <div className="flex-1 min-h-0">
        <RichNoteEditor 
          content={content} 
          onChange={setContent} 
        />
      </div>
    </div>
  )
}

export default NotePanel
