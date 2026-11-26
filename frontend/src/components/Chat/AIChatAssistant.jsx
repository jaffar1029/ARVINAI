import React, { useState, useRef, useEffect } from 'react'
import { 
  MessageSquare, X, Send, Sparkles, BookOpen, 
  HelpCircle, FileText, Copy, Check, RefreshCw, Minimize2, Download
} from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { useStore } from '../../store/useStore'
import api from '../../api/axios'
import { Button } from '../ui/Button'
import { GlassCard } from '../ui/GlassCard'

export default function AIChatAssistant() {
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: "Hi! I'm your AI Tutor. I can help you generate notes, explain concepts, or answer questions about your learning path. How can I help you today?"
    }
  ])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [copiedId, setCopiedId] = useState(null)
  const messagesEndRef = useRef(null)
  
  // Draggable state
  const [position, setPosition] = useState({ x: window.innerWidth - 80, y: window.innerHeight - 80 })
  const [isDragging, setIsDragging] = useState(false)
  const dragOffset = useRef({ x: 0, y: 0 })
  const hasMoved = useRef(false)
  const buttonRef = useRef(null)

  const { learningPath, modules } = useStore()

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, isOpen])

  // Handle Window Resize to keep button on screen
  useEffect(() => {
    const handleResize = () => {
        setPosition(prev => ({
            x: Math.min(prev.x, window.innerWidth - 80),
            y: Math.min(prev.y, window.innerHeight - 80)
        }))
    }
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  // Drag Handlers
  const handleMouseDown = (e) => {
    if (e.button !== 0) return // Only left click
    setIsDragging(true)
    hasMoved.current = false
    const rect = buttonRef.current.getBoundingClientRect()
    dragOffset.current = {
      x: e.clientX - rect.left,
      y: e.clientY - rect.top
    }
    e.preventDefault()
  }

  useEffect(() => {
    const handleMouseMove = (e) => {
      if (!isDragging) return
      
      hasMoved.current = true
      let newX = e.clientX - dragOffset.current.x
      let newY = e.clientY - dragOffset.current.y

      // Clamp to screen
      const maxX = window.innerWidth - 70
      const maxY = window.innerHeight - 70
      
      newX = Math.max(10, Math.min(newX, maxX))
      newY = Math.max(10, Math.min(newY, maxY))

      setPosition({ x: newX, y: newY })
    }

    const handleMouseUp = () => {
      setIsDragging(false)
    }

    if (isDragging) {
      window.addEventListener('mousemove', handleMouseMove)
      window.addEventListener('mouseup', handleMouseUp)
    }
    return () => {
      window.removeEventListener('mousemove', handleMouseMove)
      window.removeEventListener('mouseup', handleMouseUp)
    }
  }, [isDragging])

  const toggleChat = () => {
    if (!hasMoved.current) {
        setIsOpen(!isOpen)
    }
  }

  const getContext = () => {
    if (!learningPath) return "General learning context."
    
    let context = `Current Learning Path: ${learningPath.target_role}.\n`
    if (modules && modules.length > 0) {
      // Find active module
      const activeModule = modules.find(m => !m.is_locked && !m.is_completed) || modules[0]
      if (activeModule) {
        context += `Current Module: ${activeModule.title} (Week ${activeModule.step}).\n`
        context += `Description: ${activeModule.description}\n`
      }
    }
    return context
  }

  const sendMessage = async (text = input) => {
    if (!text.trim() || isLoading) return

    const userMsg = { role: 'user', content: text }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setIsLoading(true)

    try {
      const context = getContext()
      // Convert messages to history format expected by backend
      const history = messages.map(m => ({ role: m.role, content: m.content }))

      const response = await api.post('/api/chat/', {
        message: text,
        history: history,
        context: context
      })

      const aiMsg = { role: 'assistant', content: response.data.response }
      setMessages(prev => [...prev, aiMsg])
    } catch (error) {
      console.error('Chat Error:', error)
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        content: "I'm sorry, I encountered an error while processing your request. Please try again." 
      }])
    } finally {
      setIsLoading(false)
    }
  }

  const handleCopy = async (text, id) => {
    try {
      await navigator.clipboard.writeText(text)
      setCopiedId(id)
      setTimeout(() => setCopiedId(null), 2000)
    } catch (err) {
      console.error('Failed to copy:', err)
      // Fallback for older browsers or non-secure contexts
      const textArea = document.createElement("textarea")
      textArea.value = text
      document.body.appendChild(textArea)
      textArea.focus()
      textArea.select()
      try {
        document.execCommand('copy')
        setCopiedId(id)
        setTimeout(() => setCopiedId(null), 2000)
      } catch (err) {
        console.error('Fallback copy failed', err)
      }
      document.body.removeChild(textArea)
    }
  }

  const handleQuickAction = (action) => {
    let prompt = ""
    switch (action) {
      case 'notes':
        prompt = "Generate structured study notes for the current module topic."
        break
      case 'explain':
        prompt = "Explain the key concepts of this week's lesson in simple terms."
        break
      case 'summarize':
        prompt = "Summarize what I should have learned so far in this module."
        break
      default:
        return
    }
    sendMessage(prompt)
  }

  const handleDownload = () => {
    const content = messages.map(m => `**${m.role.toUpperCase()}**: ${m.content}`).join('\n\n')
    const blob = new Blob([content], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `ai-tutor-chat-${new Date().toISOString().slice(0,10)}.md`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  // Calculate window position logic
  const isLeft = position.x < window.innerWidth / 2
  const isTop = position.y < window.innerHeight / 2
  
  const windowStyle = {
      position: 'fixed',
      zIndex: 50,
      // If button is on left, show window to right. Else to left.
      left: isLeft ? position.x + 80 : position.x - 410,
      // If button is on top, show window below. Else above.
      top: isTop ? position.y : position.y - 610,
      // Ensure it doesn't go off screen vertically
      ...(isTop ? { maxHeight: `calc(100vh - ${position.y + 20}px)` } : { maxHeight: `calc(${position.y}px - 20px)` })
  }

  // Adjust if window would go off screen horizontally
  if (windowStyle.left < 10) windowStyle.left = 10
  if (windowStyle.left + 400 > window.innerWidth) windowStyle.left = window.innerWidth - 410

  return (
    <>
      {/* Floating Toggle Button */}
      <button
        ref={buttonRef}
        onMouseDown={handleMouseDown}
        onClick={toggleChat}
        style={{ left: position.x, top: position.y }}
        className={`fixed z-50 p-4 rounded-full shadow-2xl transition-transform duration-100 hover:scale-110 cursor-move touch-none ${
          isOpen 
            ? 'bg-secondary text-foreground rotate-90' 
            : 'bg-gradient-to-r from-primary to-purple-600 text-white animate-bounce-slow'
        }`}
      >
        {isOpen ? <X className="w-6 h-6" /> : <MessageSquare className="w-6 h-6" />}
      </button>

      {/* Chat Window */}
      <div
        style={windowStyle}
        className={`w-[400px] max-w-[calc(100vw-2rem)] h-[600px] transition-all duration-300 transform origin-bottom-right ${
          isOpen 
            ? 'scale-100 opacity-100' 
            : 'scale-95 opacity-0 pointer-events-none'
        }`}
      >
        <GlassCard className="h-full overflow-hidden border-primary/20 shadow-2xl backdrop-blur-xl bg-background/95">
          <div className="flex flex-col h-full">
            {/* Header */}
            <div className="p-4 border-b border-border bg-primary/5 flex items-center justify-between shrink-0">
              <div className="flex items-center gap-2">
              <div className="p-2 bg-primary/20 rounded-lg">
                <Sparkles className="w-5 h-5 text-primary" />
              </div>
              <div>
                <h3 className="font-bold text-foreground">AI Tutor</h3>
                <p className="text-xs text-muted-foreground flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
                  Online
                </p>
              </div>
            </div>
            <Button variant="ghost" size="sm" onClick={handleDownload} title="Export Chat">
              <Download className="w-4 h-4 text-muted-foreground" />
            </Button>
            <Button variant="ghost" size="sm" onClick={() => setMessages([])} title="Clear Chat">
              <RefreshCw className="w-4 h-4 text-muted-foreground" />
            </Button>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4 custom-scrollbar">
            {messages.map((msg, idx) => (
              <div
                key={idx}
                className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[85%] rounded-2xl p-3 ${
                    msg.role === 'user'
                      ? 'bg-primary text-primary-foreground rounded-tr-none'
                      : 'bg-secondary/50 border border-border rounded-tl-none'
                  }`}
                >
                  {msg.role === 'assistant' ? (
                    <div className="prose prose-sm dark:prose-invert max-w-none">
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>
                        {msg.content}
                      </ReactMarkdown>
                      <div className="mt-2 flex justify-end border-t border-border/50 pt-2">
                        <button
                          onClick={() => handleCopy(msg.content, idx)}
                          className="text-xs text-muted-foreground hover:text-foreground flex items-center gap-1 transition-colors"
                        >
                          {copiedId === idx ? (
                            <>
                              <Check className="w-3 h-3" /> Copied
                            </>
                          ) : (
                            <>
                              <Copy className="w-3 h-3" /> Copy
                            </>
                          )}
                        </button>
                      </div>
                    </div>
                  ) : (
                    <p className="text-sm">{msg.content}</p>
                  )}
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="flex justify-start">
                <div className="bg-secondary/50 border border-border rounded-2xl rounded-tl-none p-4 flex items-center gap-2">
                  <div className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Quick Actions */}
          {messages.length < 3 && (
            <div className="px-4 py-2 flex gap-2 overflow-x-auto custom-scrollbar">
              <button
                onClick={() => handleQuickAction('notes')}
                className="flex items-center gap-1 px-3 py-1.5 bg-secondary/30 hover:bg-secondary/50 border border-border rounded-full text-xs whitespace-nowrap transition-colors"
              >
                <FileText className="w-3 h-3 text-blue-400" /> Generate Notes
              </button>
              <button
                onClick={() => handleQuickAction('explain')}
                className="flex items-center gap-1 px-3 py-1.5 bg-secondary/30 hover:bg-secondary/50 border border-border rounded-full text-xs whitespace-nowrap transition-colors"
              >
                <HelpCircle className="w-3 h-3 text-green-400" /> Explain Concept
              </button>
              <button
                onClick={() => handleQuickAction('summarize')}
                className="flex items-center gap-1 px-3 py-1.5 bg-secondary/30 hover:bg-secondary/50 border border-border rounded-full text-xs whitespace-nowrap transition-colors"
              >
                <BookOpen className="w-3 h-3 text-purple-400" /> Summarize
              </button>
            </div>
          )}

            {/* Input Area */}
            <div className="p-4 border-t border-border bg-background/50 backdrop-blur-sm shrink-0">
              <div className="relative flex items-center gap-2">
                <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
                placeholder="Ask anything..."
                className="flex-1 bg-secondary/30 border border-border rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all placeholder:text-muted-foreground"
                disabled={isLoading}
              />
              <Button
                size="icon"
                onClick={() => sendMessage()}
                disabled={!input.trim() || isLoading}
                className={`rounded-xl transition-all duration-300 ${
                  input.trim() ? 'bg-primary hover:bg-primary/90' : 'bg-muted text-muted-foreground'
                }`}
              >
                <Send className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </div>
        </GlassCard>
      </div>
    </>
  )
}