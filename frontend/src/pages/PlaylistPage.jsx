import { useEffect, useMemo, useState, useCallback } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import ReactPlayer from 'react-player'
import { Youtube, PlayCircle, ArrowLeft, Clock, Sparkles, FileText, List, PenTool, GripVertical } from 'lucide-react'
import { useStore } from '../store/useStore'
import { GlassCard } from '../components/ui/GlassCard'
import { Badge } from '../components/ui/Badge'
import { Button } from '../components/ui/Button'
import SEO from '../components/SEO'
import { cn } from '../lib/utils'
import NotePanel from '../components/Notes/NotePanel'

export default function PlaylistPage() {
  const { skillName } = useParams()
  const { learningPath, fetchLearningPath } = useStore()
  const navigate = useNavigate()
  const activeVideoState = useState(null)
  const [activeVideo, setActiveVideo] = activeVideoState
  const [loading, setLoading] = useState(true)
  const [sidebarMode, setSidebarMode] = useState('playlist') // 'playlist' | 'notes'

  // Resize Logic
  const [sidebarWidth, setSidebarWidth] = useState(400)
  const [isResizing, setIsResizing] = useState(false)

  const startResizing = useCallback((e) => {
    e.preventDefault()
    setIsResizing(true)
  }, [])

  const stopResizing = useCallback(() => {
    setIsResizing(false)
  }, [])

  const resize = useCallback(
    (e) => {
      if (isResizing) {
        const newWidth = window.innerWidth - e.clientX
        if (newWidth > 300 && newWidth < window.innerWidth * 0.6) {
          setSidebarWidth(newWidth)
        }
      }
    },
    [isResizing]
  )

  useEffect(() => {
    if (isResizing) {
      window.addEventListener('mousemove', resize)
      window.addEventListener('mouseup', stopResizing)
    }
    return () => {
      window.removeEventListener('mousemove', resize)
      window.removeEventListener('mouseup', stopResizing)
    }
  }, [isResizing, resize, stopResizing])

  // Helper to extract video ID
  const getVideoId = (url) => {
    if (!url) return null
    const regExp = /^.*(youtu.be\/|v\/|u\/\w\/|embed\/|watch\?v=|&v=)([^#&?]*).*/
    const match = url.match(regExp)
    return (match && match[2].length === 11) ? match[2] : null
  }

  const currentVideoId = useMemo(() => activeVideo ? getVideoId(activeVideo.url) : null, [activeVideo])

  useEffect(() => {
    const load = async () => {
      if (!learningPath) {
        await fetchLearningPath()
      }
      setLoading(false)
    }
    load()
  }, [learningPath, fetchLearningPath])

  const playlist = useMemo(() => {
    if (!learningPath || !learningPath.milestones || !skillName) return null
    
    // Find the milestone for this skill
    const milestone = learningPath.milestones.find(
      m => m.skill_name.toLowerCase() === skillName.toLowerCase()
    )

    if (!milestone) return null

    // Prefer the curated playlist from backend
    if (milestone.playlist && milestone.playlist.videos && milestone.playlist.videos.length > 0) {
        return {
            title: `Mastering ${milestone.skill_name}`,
            description: milestone.playlist.description || milestone.description,
            videos: milestone.playlist.videos.map(v => ({
                title: v.title,
                url: v.url || `https://www.youtube.com/watch?v=${v.id}`,
                duration: v.duration || '10-20 min'
            }))
        }
    }

    // Fallback to resources if no playlist
    const resources = milestone.resources || []
    const videoResources = resources.filter(r => r.url && (r.type === 'video' || r.url.includes('youtube') || r.url.includes('youtu.be')))
    
    if (videoResources.length > 0) {
        return {
            title: `Mastering ${milestone.skill_name}`,
            description: milestone.description,
            videos: videoResources.map(r => ({
                title: r.title,
                url: r.url,
                duration: '10-20 min'
            }))
        }
    }

    return null
  }, [learningPath, skillName])

  useEffect(() => {
    if (playlist && playlist.videos.length > 0 && !activeVideo) {
      setActiveVideo(playlist.videos[0])
    }
  }, [playlist, activeVideo, setActiveVideo])

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen gap-4">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
        <p className="text-muted-foreground">Loading playlist...</p>
      </div>
    )
  }

  if (!playlist) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen gap-4 relative z-10">
        <GlassCard className="text-center p-10">
            <div className="w-20 h-20 bg-card rounded-full flex items-center justify-center mx-auto mb-6 border border-border">
                <Youtube className="w-10 h-10 text-red-500" />
            </div>
            <h2 className="text-2xl font-bold text-foreground mb-2">Playlist Not Found</h2>
            <p className="text-muted-foreground mb-6">Could not find a playlist for skill: {skillName}</p>
            <Button onClick={() => navigate('/learning-path')} variant="outline">
            Return to Learning Path
            </Button>
        </GlassCard>
      </div>
    )
  }

  return (
    <div className="space-y-8 relative z-10 pb-20">
      <SEO title={`${playlist.title} | ARVIN.AI`} />
      
      <div className="flex flex-col gap-4">
        <button 
          onClick={() => navigate('/learning-path')} 
          className="text-sm text-muted-foreground hover:text-foreground flex items-center gap-2 transition-colors w-fit group"
        >
          <ArrowLeft className="w-4 h-4 group-hover:-translate-x-1 transition-transform" />
          Back to Learning Path
        </button>
        <div>
          <h1 className="text-3xl font-bold text-foreground flex items-center gap-3">
            <div className="p-2 bg-red-500/20 rounded-lg text-red-500 border border-red-500/30">
              <Youtube className="w-6 h-6" />
            </div>
            {playlist.title}
          </h1>
          <p className="text-muted-foreground mt-2 max-w-2xl text-lg">{playlist.description}</p>
        </div>
      </div>

      <div className="flex flex-col lg:flex-row gap-4 h-[calc(100vh-140px)] min-h-[600px]">
        {/* Video Section */}
        <div className="flex-1 min-w-0 flex flex-col overflow-hidden">
          <GlassCard className="p-0 border-0 shadow-2xl ring-1 ring-border relative group flex-shrink-0 overflow-hidden flex flex-col h-full">
            <div className="flex-1 bg-black relative min-h-[300px]">
              {activeVideo && (
                <ReactPlayer 
                  url={activeVideo.url} 
                  width="100%" 
                  height="100%" 
                  controls 
                  playing 
                  style={{ position: 'absolute', top: 0, left: 0 }} 
                />
              )}
            </div>
            <div className="p-5 bg-card backdrop-blur-md border-t border-border flex-shrink-0">
              <div className="flex items-center gap-3 mb-3">
                <Badge variant="primary" className="animate-pulse bg-primary/20 text-primary border-primary/30">Now Playing</Badge>
                {activeVideo && (
                  <span className="text-sm text-muted-foreground flex items-center gap-1">
                    <Clock className="w-3 h-3" /> {activeVideo.duration}
                  </span>
                )}
              </div>
              <h2 className="text-2xl font-bold text-foreground">{activeVideo?.title}</h2>
              <p className="text-white/60 mt-2 line-clamp-2 hover:line-clamp-none transition-all">{activeVideo?.description}</p>
            </div>
          </GlassCard>
        </div>

        {/* Resizer Handle */}
        <div
          className="hidden lg:flex w-4 cursor-col-resize items-center justify-center hover:bg-primary/10 transition-colors -ml-2 -mr-2 z-10 select-none"
          onMouseDown={startResizing}
        >
          <div className={`w-1 h-12 rounded-full transition-colors ${isResizing ? 'bg-primary' : 'bg-border'}`} />
        </div>

        {/* Sidebar Section */}
        <div 
          className="flex-shrink-0 flex flex-col h-full w-full lg:w-[var(--width)] transition-[width] duration-0"
          style={{ '--width': `${sidebarWidth}px` }}
        >
          <GlassCard className="flex-1 flex flex-col p-0 overflow-hidden h-full">
          <div className="flex border-b border-border bg-card/50 flex-shrink-0">
            <button 
              onClick={() => setSidebarMode('playlist')}
              className={cn(
                "flex-1 p-3 text-sm font-medium flex items-center justify-center gap-2 transition-colors relative", 
                sidebarMode === 'playlist' 
                  ? "text-primary bg-primary/5" 
                  : "text-muted-foreground hover:bg-secondary/50 hover:text-foreground"
              )}
            >
              <List className="w-4 h-4" />
              Playlist
              {sidebarMode === 'playlist' && (
                <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-primary" />
              )}
            </button>
            <button 
              onClick={() => setSidebarMode('notes')}
              className={cn(
                "flex-1 p-3 text-sm font-medium flex items-center justify-center gap-2 transition-colors relative", 
                sidebarMode === 'notes' 
                  ? "text-primary bg-primary/5" 
                  : "text-muted-foreground hover:bg-secondary/50 hover:text-foreground"
              )}
            >
              <PenTool className="w-4 h-4" />
              Notes
              {sidebarMode === 'notes' && (
                <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-primary" />
              )}
            </button>
          </div>

          {sidebarMode === 'playlist' ? (
            <>
              <div className="p-4 border-b border-border bg-card/30 flex-shrink-0">
                <h3 className="font-bold text-foreground flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-primary" />
                    Up Next
                </h3>
                <p className="text-xs text-muted-foreground mt-1">{playlist.videos.length} videos in this series</p>
              </div>
              
              <div className="space-y-1 overflow-y-auto pr-2 custom-scrollbar p-2 flex-1">
                {playlist.videos.map((video, index) => (
                  <button
                    key={video.url}
                    onClick={() => setActiveVideo(video)}
                    className={cn(
                      "w-full text-left p-3 rounded-xl border transition-all duration-200 group",
                      activeVideo?.url === video.url 
                        ? "border-primary/50 bg-primary/10 ring-1 ring-primary/30" 
                        : "border-transparent hover:bg-secondary/20 hover:border-border"
                    )}
                  >
                    <div className="flex items-start gap-3">
                      <div className={cn(
                        "w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 mt-1 transition-colors",
                        activeVideo?.url === video.url 
                          ? "bg-primary text-primary-foreground shadow-lg shadow-primary/30" 
                          : "bg-secondary/20 text-muted-foreground group-hover:text-foreground group-hover:bg-secondary/30"
                      )}>
                        {activeVideo?.url === video.url ? <PlayCircle className="w-4 h-4 fill-current" /> : <span className="text-xs font-bold">{index + 1}</span>}
                      </div>
                      <div>
                        <p className={cn(
                          "font-medium text-sm line-clamp-2 transition-colors",
                          activeVideo?.url === video.url ? "text-primary" : "text-muted-foreground group-hover:text-foreground"
                        )}>
                          {video.title}
                        </p>
                        <p className="text-xs text-muted-foreground mt-1">{video.duration}</p>
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            </>
          ) : (
            <div className="flex-1 overflow-hidden p-4 bg-card/30 h-full">
              {currentVideoId ? (
                <NotePanel videoId={currentVideoId} />
              ) : (
                <div className="h-full flex flex-col items-center justify-center text-muted-foreground p-4 text-center border-2 border-dashed border-border/50 rounded-xl">
                  <FileText className="w-12 h-12 mb-4 opacity-20" />
                  <p>Select a video to start taking notes</p>
                </div>
              )}
            </div>
          )}
        </GlassCard>
        </div>
      </div>
    </div>
  )
}
