import { useEffect, useState, useRef, useMemo } from 'react'
import { useNavigate } from 'react-router-dom'
import { 
  PlayCircle, BookOpen, CheckCircle, Lock, ChevronRight, 
  Clock, Award, ArrowLeft, Brain, FileText, Sparkles, Zap,
  List, PenTool, PanelLeftClose, PanelLeftOpen
} from 'lucide-react'
import ReactPlayer from 'react-player/youtube'
import { useStore } from '../store/useStore'
import { GlassCard } from '../components/ui/GlassCard'
import { Button } from '../components/ui/Button'
import { Badge } from '../components/ui/Badge'
import SEO from '../components/SEO'
import QuizPanel from '../components/QuizPanel'
import NotePanel from '../components/Notes/NotePanel'

export default function MyLearning() {
  const { 
    learningPath, fetchLearningPath, 
    modules, fetchModules, updateItemProgress,
    user, addModule, addModuleItem,
    generateModuleContent
  } = useStore()
  
  const navigate = useNavigate()
  const [selectedModuleId, setSelectedModuleId] = useState(null)
  const [activeTab, setActiveTab] = useState('videos') // videos | readings | quiz
  const [loading, setLoading] = useState(true)
  const [activeVideo, setActiveVideo] = useState(null)
  const [generationStatus, setGenerationStatus] = useState(null)
  const [videoSidebarMode, setVideoSidebarMode] = useState('list') // 'list' | 'notes'
  const [isSidebarOpen, setIsSidebarOpen] = useState(true)

  const selectedModule = modules.find(m => m.id === selectedModuleId) || null

  // Helper to extract video ID for notes
  const getVideoId = (url) => {
    if (!url) return null
    const regExp = /^.*(youtu.be\/|v\/|u\/\w\/|embed\/|watch\?v=|&v=)([^#&?]*).*/
    const match = url.match(regExp)
    return (match && match[2].length === 11) ? match[2] : null
  }

  const currentVideoId = useMemo(() => activeVideo ? getVideoId(activeVideo.url) : null, [activeVideo])

  // WebSocket Connection
  useEffect(() => {
    if (!user || !learningPath) return

    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${wsProtocol}//${window.location.hostname}:8000/ws/learning-updates/${user.id}/${learningPath.id}`
    const ws = new WebSocket(wsUrl)

    ws.onopen = () => {
      console.log('Connected to Learning Updates Stream')
    }

    ws.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data)
        const { type, data } = message

        if (type === 'module_generated') {
            addModule({
                id: data.module_id,
                step: data.week,
                title: data.title,
                description: data.description || "Loading content...",
                is_locked: data.week > 1,
                is_completed: false,
                estimated_duration: 0,
                items: [],
                videos: [],
                readings: []
            })
        } else if (type === 'module_item_added') {
            addModuleItem(data.module_id, {
                id: data.resource.id,
                title: data.resource.title,
                type: data.resource.type,
                url: data.resource.url,
                thumbnail: data.resource.thumbnail,
                duration: data.resource.duration,
                provider: data.resource.provider,
                progress: { completed: false }
            })
        } else if (type === 'progress_update') {
            console.log("Progress:", data.message)
            setGenerationStatus(data.message)
            if (data.status === 'completed') {
                setTimeout(() => setGenerationStatus(null), 3000)
            }
        }
      } catch (e) {
        console.error('WS Error', e)
      }
    }

    return () => {
      ws.close()
    }
  }, [user, learningPath, addModule, addModuleItem])

  useEffect(() => {
    const load = async () => {
      let path = learningPath
      if (!path) {
        path = await fetchLearningPath()
      }
      
      if (path) {
        const mods = await fetchModules(path.id)
        if (mods && mods.length > 0) {
          // Select first unlocked module or the one in progress
          const active = mods.find(m => !m.is_locked && !m.is_completed) || mods[0]
          console.log("Auto-selecting module:", active.id)
          setSelectedModuleId(active.id)
          if (active.videos && active.videos.length > 0) {
             setActiveVideo(active.videos[0])
          } else if (active.items && active.items.length > 0) {
             // Fallback if videos array not yet populated (should be handled by store now)
             const firstVideo = active.items.find(i => i.type === 'video')
             if (firstVideo) setActiveVideo(firstVideo)
          }
        } else {
            console.log("No modules found for path:", path.id)
        }
      }
      setLoading(false)
    }
    load()
  }, [fetchLearningPath, fetchModules])

  // Ensure selection if modules exist but nothing selected
  useEffect(() => {
    if (!loading && modules.length > 0 && !selectedModuleId) {
        const active = modules.find(m => !m.is_locked && !m.is_completed) || modules[0]
        setSelectedModuleId(active.id)
    }
  }, [loading, modules, selectedModuleId])

  const handleVideoProgress = (state) => {
    if (!activeVideo || !selectedModule) return
    
    // Update every 10 seconds or so (debounce in real app)
    if (Math.floor(state.playedSeconds) % 10 === 0) {
      updateItemProgress(
        selectedModule.id, 
        activeVideo.id, 
        Math.floor(state.playedSeconds),
        state.played >= 0.9 // Mark complete at 90%
      )
    }
  }

  const handleVideoEnded = () => {
    if (!activeVideo || !selectedModule) return
    updateItemProgress(selectedModule.id, activeVideo.id, activeVideo.duration, true)
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  if (!learningPath) {
    return (
      <div className="text-center py-20">
        <h2 className="text-2xl font-bold text-foreground">No Active Learning Path</h2>
        <Button onClick={() => navigate('/learning-path')} className="mt-4" variant="glow">Create One</Button>
      </div>
    )
  }

  return (
    <div className="min-h-screen pb-20 relative z-10">
      <SEO title="My Learning | ARVIN.AI" />
      
      {/* Header */}
      <div className="sticky top-0 z-20 backdrop-blur-xl border-b border-border bg-background/80">
        <div className="max-w-[1800px] mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button 
              onClick={() => navigate('/dashboard')}
              className="p-2 hover:bg-secondary/20 rounded-lg transition-colors text-muted-foreground hover:text-foreground"
            >
              <ArrowLeft className="w-5 h-5" />
            </button>
            <h1 className="text-xl font-bold text-foreground flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-primary" />
              {learningPath.target_role} Mastery
            </h1>
          </div>
          <div className="flex items-center gap-4">
            <div className="hidden md:block">
              <div className="flex items-center gap-2 text-sm text-muted-foreground mb-1">
                <span>Overall Progress</span>
                <span className="text-foreground font-bold">{learningPath.overall_progress || 0}%</span>
              </div>
              <div className="h-1.5 w-32 bg-secondary/20 rounded-full overflow-hidden">
                <div 
                  className="h-full bg-gradient-to-r from-primary to-secondary transition-all duration-500"
                  style={{ width: `${learningPath.overall_progress || 0}%` }}
                />
              </div>
            </div>
            <Badge variant="primary" className="bg-primary/20 text-primary border-primary/30">
              Week {selectedModule?.step || 1}
            </Badge>
          </div>
        </div>
      </div>

      <div className="max-w-[1800px] mx-auto px-4 sm:px-6 lg:px-8 py-8 grid grid-cols-1 lg:grid-cols-12 gap-8 transition-all duration-300">
        
        {/* Sidebar: Modules List */}
        <div className={`${isSidebarOpen ? 'lg:col-span-3' : 'hidden'} space-y-4 h-[calc(100vh-8rem)] overflow-y-auto pr-2 custom-scrollbar transition-all duration-300`}>
          {modules.map((module) => (
            <button
              key={module.id}
              disabled={module.is_locked}
              onClick={() => {
                setSelectedModuleId(module.id)
                const firstVideo = module.videos && module.videos.length > 0 
                    ? module.videos[0] 
                    : module.items.find(i => i.type === 'video')
                if (firstVideo) setActiveVideo(firstVideo)
              }}
              className={`w-full text-left transition-all duration-300 group ${
                module.is_locked ? 'opacity-60 cursor-not-allowed' : ''
              }`}
            >
              <GlassCard 
                className={`p-4 border-l-4 transition-all duration-300 ${
                  selectedModuleId === module.id 
                    ? 'border-l-primary bg-secondary/20 translate-x-2' 
                    : module.is_completed 
                      ? 'border-l-green-500 hover:bg-secondary/10' 
                      : 'border-l-muted hover:bg-secondary/10'
                }`}
                hoverEffect={!module.is_locked && selectedModuleId !== module.id}
              >
                <div className="flex justify-between items-start mb-2">
                  <span className="text-xs font-mono text-muted-foreground uppercase tracking-wider">Week {module.step}</span>
                  {module.is_locked ? (
                    <Lock className="w-4 h-4 text-muted-foreground" />
                  ) : module.is_completed ? (
                    <CheckCircle className="w-4 h-4 text-green-500" />
                  ) : (
                    <PlayCircle className={`w-4 h-4 ${selectedModuleId === module.id ? 'text-primary' : 'text-muted-foreground'}`} />
                  )}
                </div>
                <h3 className={`font-bold transition-colors ${selectedModuleId === module.id ? 'text-foreground' : 'text-muted-foreground group-hover:text-foreground'}`}>
                  {module.title}
                </h3>
                <div className="flex items-center gap-3 mt-3 text-xs text-muted-foreground">
                  <span className="flex items-center gap-1">
                    <Clock className="w-3 h-3" /> {Math.round(module.estimated_duration / 60)}h
                  </span>
                  <span className="flex items-center gap-1">
                    <FileText className="w-3 h-3" /> {module.items.length} Items
                  </span>
                </div>
              </GlassCard>
            </button>
          ))}
        </div>

        {/* Main Content Area */}
        <div className={`${isSidebarOpen ? 'lg:col-span-9' : 'lg:col-span-12'} transition-all duration-300`}>
          <div className="flex justify-end mb-2">
            <Button 
                variant="ghost" 
                size="sm" 
                onClick={() => setIsSidebarOpen(!isSidebarOpen)} 
                className="text-muted-foreground hover:text-foreground"
            >
                {isSidebarOpen ? (
                    <>
                        <PanelLeftClose className="w-4 h-4 mr-2" />
                        Focus Mode
                    </>
                ) : (
                    <>
                        <PanelLeftOpen className="w-4 h-4 mr-2" />
                        Show Modules
                    </>
                )}
            </Button>
          </div>
          {selectedModule ? (
            <div className="space-y-6">
              {/* Module Header */}
              <div className="relative">
                <div className="absolute -left-4 top-0 bottom-0 w-1 bg-gradient-to-b from-primary to-transparent opacity-50 rounded-full"></div>
                <h2 className="text-3xl font-bold text-foreground mb-2">{selectedModule.title}</h2>
                <p className="text-muted-foreground text-lg leading-relaxed">{selectedModule.description}</p>
                
                {/* Generation Status Banner */}
                {generationStatus && (
                    <div className="mt-4 p-4 bg-primary/10 border border-primary/20 rounded-xl flex items-center gap-3 text-primary animate-pulse backdrop-blur-sm">
                        <div className="w-5 h-5 border-2 border-primary border-t-transparent rounded-full animate-spin"></div>
                        <span className="font-medium">{generationStatus}</span>
                    </div>
                )}
              </div>

              {/* Tabs */}
              <div className="flex border-b border-border">
                {[
                  { id: 'videos', label: 'Video Lessons', icon: PlayCircle },
                  { id: 'readings', label: 'Readings', icon: BookOpen },
                  { id: 'quiz', label: 'Quiz & Unlock', icon: Brain }
                ].map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`px-6 py-4 text-sm font-medium border-b-2 transition-all duration-300 flex items-center gap-2 ${
                      activeTab === tab.id 
                        ? 'border-primary text-primary bg-secondary/10' 
                        : 'border-transparent text-muted-foreground hover:text-foreground hover:bg-secondary/10'
                    }`}
                  >
                    <tab.icon className={`w-4 h-4 ${activeTab === tab.id ? 'text-primary' : ''}`} />
                    {tab.label}
                  </button>
                ))}
              </div>

              {/* Tab Content */}
              <div className="min-h-[400px] animate-in fade-in slide-in-from-bottom-4 duration-500">
                {activeTab === 'videos' && (
                  <div className={`${!isSidebarOpen ? 'grid grid-cols-1 lg:grid-cols-3 gap-6' : 'space-y-6'}`}>
                    {/* Video Player Section */}
                    <div className={`${!isSidebarOpen ? 'lg:col-span-2' : ''}`}>
                        {activeVideo ? (
                          <div className="aspect-video bg-black rounded-2xl overflow-hidden shadow-2xl border border-border relative group">
                            <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-10"></div>
                            <ReactPlayer
                              url={activeVideo.url}
                              width="100%"
                              height="100%"
                              controls
                              onProgress={handleVideoProgress}
                              onEnded={handleVideoEnded}
                              playing={false}
                            />
                          </div>
                        ) : (
                          <div className="aspect-video bg-card rounded-2xl flex flex-col items-center justify-center text-muted-foreground border border-border">
                            <PlayCircle className="w-12 h-12 mb-2 opacity-50" />
                            <p>Select a video to start watching</p>
                          </div>
                        )}
                    </div>

                    {/* Video List / Notes Toggle Section */}
                    <div className={`${!isSidebarOpen ? 'lg:col-span-1 flex flex-col h-[600px]' : ''}`}>
                        <div className="flex items-center justify-between border-b border-border mb-4">
                          <div className="flex gap-4">
                            <button
                              onClick={() => setVideoSidebarMode('list')}
                              className={`pb-2 text-sm font-medium flex items-center gap-2 transition-colors relative ${
                                videoSidebarMode === 'list' ? 'text-primary' : 'text-muted-foreground hover:text-foreground'
                              }`}
                            >
                              <List className="w-4 h-4" />
                              Lesson List
                              {videoSidebarMode === 'list' && <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-primary" />}
                            </button>
                            <button
                              onClick={() => setVideoSidebarMode('notes')}
                              className={`pb-2 text-sm font-medium flex items-center gap-2 transition-colors relative ${
                                videoSidebarMode === 'notes' ? 'text-primary' : 'text-muted-foreground hover:text-foreground'
                              }`}
                            >
                              <PenTool className="w-4 h-4" />
                              My Notes
                              {videoSidebarMode === 'notes' && <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-primary" />}
                            </button>
                          </div>
                        </div>

                        <div className={`${!isSidebarOpen ? 'flex-1 overflow-y-auto pr-2 custom-scrollbar' : ''}`}>
                            {videoSidebarMode === 'list' ? (
                              <div className="space-y-2">
                                {selectedModule.videos && selectedModule.videos.length > 0 ? (
                                  selectedModule.videos.map((item, idx) => (
                                  <button
                                    key={item.id}
                                    onClick={() => setActiveVideo(item)}
                                    className={`w-full flex items-center gap-4 p-3 rounded-xl transition-all duration-200 group ${
                                      activeVideo?.id === item.id 
                                        ? 'bg-primary/10 border border-primary/30' 
                                        : 'hover:bg-secondary/10 border border-transparent hover:border-border'
                                    }`}
                                  >
                                    <div className="relative w-32 aspect-video bg-gray-800 rounded-lg overflow-hidden shrink-0 border border-border group-hover:border-border transition-colors">
                                      <img src={item.thumbnail} alt="" className="w-full h-full object-cover opacity-80 group-hover:opacity-100 transition-opacity" />
                                      {item.progress.completed && (
                                        <div className="absolute inset-0 bg-black/60 flex items-center justify-center backdrop-blur-sm">
                                          <CheckCircle className="w-6 h-6 text-green-500" />
                                        </div>
                                      )}
                                      <div className="absolute bottom-1 right-1 bg-black/80 px-1.5 py-0.5 rounded text-[10px] text-white font-mono">
                                        {Math.round(item.duration / 60)}:00
                                      </div>
                                    </div>
                                    <div className="text-left flex-1 min-w-0">
                                      <h4 className={`font-medium truncate transition-colors ${activeVideo?.id === item.id ? 'text-primary' : 'text-muted-foreground group-hover:text-foreground'}`}>
                                        {idx + 1}. {item.title}
                                      </h4>
                                      <p className="text-xs text-muted-foreground mt-1 group-hover:text-muted-foreground">Video Lesson</p>
                                    </div>
                                    {activeVideo?.id === item.id && (
                                      <div className="w-2 h-2 rounded-full bg-primary animate-pulse shadow-[0_0_10px_hsl(var(--primary)/0.5)]" />
                                    )}
                                  </button>
                                ))) : (
                                  <div className="text-center py-12 text-muted-foreground bg-card rounded-2xl border border-border border-dashed">
                                      <Zap className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
                                      <p className="mb-4">No videos available yet.</p>
                                      <Button 
                                          onClick={() => {
                                              setGenerationStatus("Starting generation...")
                                              generateModuleContent(selectedModule.id)
                                          }}
                                          variant="glow"
                                      >
                                          <Sparkles className="w-4 h-4 mr-2" />
                                          Generate Content
                                      </Button>
                                  </div>
                                )}
                              </div>
                            ) : (
                              <div className={`bg-card/30 rounded-xl border border-border p-4 ${!isSidebarOpen ? 'h-full' : 'min-h-[400px]'}`}>
                                {currentVideoId ? (
                                  <NotePanel videoId={currentVideoId} />
                                ) : (
                                  <div className="h-full flex flex-col items-center justify-center text-muted-foreground p-8 text-center">
                                    <FileText className="w-12 h-12 mb-4 opacity-20" />
                                    <p>Select a video to start taking notes</p>
                                  </div>
                                )}
                              </div>
                            )}
                        </div>
                    </div>
                  </div>
                )}

                {activeTab === 'readings' && (
                  <div className="grid gap-4">
                    {(selectedModule.readings || selectedModule.items.filter(i => i.type !== 'video')).length > 0 ? (
                      (selectedModule.readings || selectedModule.items.filter(i => i.type !== 'video')).map((item) => (
                        <GlassCard key={item.id} className="p-4 flex items-start justify-between group hover:border-primary/30 transition-all duration-300" hoverEffect>
                          <div className="flex gap-4">
                            <div className="p-3 bg-blue-500/10 text-blue-500 rounded-xl border border-blue-500/20 group-hover:scale-110 transition-transform duration-300">
                              <FileText className="w-6 h-6" />
                            </div>
                            <div>
                              <h4 className="font-bold text-foreground group-hover:text-primary transition-colors">
                                <a href={item.url} target="_blank" rel="noopener noreferrer" className="hover:underline decoration-primary/50 underline-offset-4">
                                  {item.title}
                                </a>
                              </h4>
                              <p className="text-sm text-muted-foreground mt-1 flex items-center gap-2">
                                <span className="bg-secondary/20 px-2 py-0.5 rounded text-xs">{item.provider}</span>
                                <span>•</span>
                                <span>{Math.round(item.duration / 60)} min read</span>
                              </p>
                            </div>
                          </div>
                          <Button variant="outline" size="sm" onClick={() => window.open(item.url, '_blank')} className="opacity-0 group-hover:opacity-100 transition-opacity">
                            Read
                          </Button>
                        </GlassCard>
                      ))
                    ) : (
                      <div className="space-y-4">
                         {!selectedModule.is_locked ? (
                            <>
                                <div className="text-center py-4 text-muted-foreground animate-pulse flex items-center justify-center gap-2">
                                  <Sparkles className="w-4 h-4" /> Curating reading resources...
                                </div>
                                {[1, 2, 3].map(i => (
                                    <GlassCard key={i} className="p-4 flex items-center gap-4 animate-pulse opacity-50">
                                        <div className="w-12 h-12 bg-secondary/20 rounded-lg"></div>
                                        <div className="flex-1 space-y-2">
                                            <div className="h-4 bg-secondary/20 rounded w-3/4"></div>
                                            <div className="h-3 bg-secondary/20 rounded w-1/2"></div>
                                        </div>
                                    </GlassCard>
                                ))}
                            </>
                         ) : (
                            <div className="text-center py-12 text-muted-foreground bg-card rounded-2xl border border-border border-dashed">
                                <BookOpen className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
                                <p className="mb-4">No readings available yet.</p>
                                <Button 
                                    onClick={() => {
                                        setGenerationStatus("Starting generation...")
                                        generateModuleContent(selectedModule.id)
                                    }}
                                    variant="glow"
                                >
                                    <Sparkles className="w-4 h-4 mr-2" />
                                    Generate Content
                                </Button>
                            </div>
                         )}
                      </div>
                    )}
                  </div>
                )}

                {activeTab === 'quiz' && (
                  <div className="py-6">
                    {selectedModule.is_completed ? (
                      <div className="flex flex-col items-center justify-center py-10 text-center space-y-6">
                        <div className="p-6 bg-green-500/10 rounded-full text-green-500 border border-green-500/20 shadow-[0_0_30px_rgba(34,197,94,0.2)]">
                          <CheckCircle className="w-16 h-16" />
                        </div>
                        <div>
                          <h3 className="text-2xl font-bold text-foreground">Module Completed!</h3>
                          <p className="text-muted-foreground mt-2">You've mastered this week's content.</p>
                        </div>
                      </div>
                    ) : (
                      <QuizPanel 
                        skillName={selectedModule.title.includes(':') && selectedModule.title.split(':')[1].trim() ? selectedModule.title.split(':')[1].trim() : selectedModule.title.trim()} 
                        moduleId={selectedModule.id}
                        onComplete={(success) => {
                            if (success) {
                                // Refresh modules to show unlock status
                                fetchModules(learningPath.id)
                            }
                        }}
                      />
                    )}
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="h-full flex flex-col items-center justify-center text-muted-foreground min-h-[400px]">
              <div className="w-20 h-20 bg-card rounded-full flex items-center justify-center mb-4 animate-pulse">
                <Brain className="w-10 h-10 opacity-50" />
              </div>
              <p className="text-lg mb-2 font-medium text-muted-foreground">Select a module to begin learning</p>
              
              {/* Debug Info */}
              <div className="text-xs text-muted-foreground mt-8 p-4 border border-border rounded bg-black/20 backdrop-blur-sm">
                <p className="font-mono mb-2 text-muted-foreground uppercase tracking-wider">Debug Info</p>
                <p>Modules loaded: {modules.length}</p>
                <p>Selected ID: {selectedModuleId || 'null'}</p>
                <p>Loading: {loading ? 'true' : 'false'}</p>
                {modules.length > 0 && (
                    <Button 
                        size="sm" 
                        variant="outline" 
                        className="mt-2"
                        onClick={() => setSelectedModuleId(modules[0].id)}
                    >
                        Force Select Module {modules[0].id}
                    </Button>
                )}
              </div>

              {modules.length === 0 && (
                  <div className="text-center mt-4">
                      <p className="mb-4 text-sm">No modules found. Please try refreshing.</p>
                      <Button onClick={() => window.location.reload()} variant="outline">Refresh Page</Button>
                  </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
