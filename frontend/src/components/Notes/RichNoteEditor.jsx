import React, { useEffect } from 'react'
import { useEditor, EditorContent } from '@tiptap/react'
import StarterKit from '@tiptap/starter-kit'
import Image from '@tiptap/extension-image'
import Link from '@tiptap/extension-link'
import TaskList from '@tiptap/extension-task-list'
import TaskItem from '@tiptap/extension-task-item'
import Placeholder from '@tiptap/extension-placeholder'
import CharacterCount from '@tiptap/extension-character-count'
import NoteToolbar from './NoteToolbar'
import { noteService } from '../../api/noteService'

const RichNoteEditor = ({ content, onChange, onImageUpload }) => {
  const editor = useEditor({
    extensions: [
      StarterKit,
      Image.configure({
        inline: true,
        allowBase64: true,
      }),
      Link.configure({
        openOnClick: false,
        HTMLAttributes: {
          class: 'text-primary underline cursor-pointer',
        },
      }),
      TaskList,
      TaskItem.configure({
        nested: true,
      }),
      Placeholder.configure({
        placeholder: 'Start taking notes... (Markdown supported)',
      }),
      CharacterCount,
    ],
    content: content || {},
    onUpdate: ({ editor }) => {
      onChange(editor.getJSON())
    },
    editorProps: {
      attributes: {
        class: 'prose prose-sm dark:prose-invert max-w-none p-4 focus:outline-none min-h-[300px]',
      },
    },
  })

  // Update content if it changes externally (e.g. loaded from API)
  useEffect(() => {
    if (editor && content && Object.keys(content).length > 0) {
      // Only set content if editor is empty or content is different to avoid cursor jumps
      // For simplicity, we assume content prop only changes on initial load
      if (editor.isEmpty) {
         editor.commands.setContent(content)
      }
    }
  }, [content, editor])

  const handleImageUpload = async (file) => {
    try {
      const { url } = await noteService.uploadImage(file)
      if (url && editor) {
        editor.chain().focus().setImage({ src: url }).run()
      }
    } catch (error) {
      console.error("Failed to upload image", error)
      // You might want to show a toast here
    }
  }

  return (
    <div className="border border-border rounded-xl overflow-hidden bg-card shadow-sm flex flex-col h-full">
      <NoteToolbar editor={editor} onImageUpload={handleImageUpload} />
      <div className="flex-1 overflow-y-auto custom-scrollbar bg-background/50">
        <EditorContent editor={editor} />
      </div>
      {editor && (
        <div className="px-4 py-2 border-t border-border text-xs text-muted-foreground flex justify-between bg-card/50">
          <span>
            {editor.storage.characterCount?.characters() || 0} characters
          </span>
          <span>
            {editor.storage.characterCount?.words() || 0} words
          </span>
        </div>
      )}
    </div>
  )
}

export default RichNoteEditor
