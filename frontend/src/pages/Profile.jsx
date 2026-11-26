import { useState, useEffect } from 'react'
import { ArrowLeft, Upload, FileText, CheckCircle, AlertCircle, Sparkles, Pencil, X, Save, User, Trash2, RefreshCw } from 'lucide-react'
import { useStore } from '../store/useStore'
import api from '../api/axios'
import { Button } from '../components/ui/Button'
import { GlassCard } from '../components/ui/GlassCard'
import { Input } from '../components/ui/Input'
import SEO from '../components/SEO'

export default function Profile() {
  const { 
    user, 
    updateUser, 
    skills, 
    fetchSkills, 
    addSkill, 
    deleteSkill, 
    updateSkill 
  } = useStore()
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState('')

  // Skills loading state
  const [loadingSkills, setLoadingSkills] = useState(false)

  // Edit state
  const [isEditing, setIsEditing] = useState(false)
  const [editForm, setEditForm] = useState({
    full_name: user?.full_name || '',
    target_role: user?.target_role || ''
  })
  const [isUpdating, setIsUpdating] = useState(false)

  // Manual Skill Add State
  const [manualSkill, setManualSkill] = useState('')
  const [skillLevel, setSkillLevel] = useState(50)
  const [addingSkill, setAddingSkill] = useState(false)
  const [dragActive, setDragActive] = useState(false)

  useEffect(() => {
    const loadSkills = async () => {
      if (skills.length === 0) {
        setLoadingSkills(true)
        try {
          await fetchSkills()
        } catch (error) {
          console.error('Failed to fetch skills:', error)
        } finally {
          setLoadingSkills(false)
        }
      }
    }
    loadSkills()
  }, [fetchSkills, skills.length])

  const handleUpdateProfile = async () => {
    setIsUpdating(true)
    setMessage('')
    try {
      const response = await api.put('/auth/me', editForm)
      updateUser(response.data)
      setIsEditing(false)
      setMessage('✅ Profile updated successfully!')
    } catch (error) {
      setMessage('❌ Failed to update profile. Please try again.')
    } finally {
      setIsUpdating(false)
    }
  }

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const droppedFile = e.dataTransfer.files[0]
      if (droppedFile.type === 'application/pdf') {
        setFile(droppedFile)
      } else {
        setMessage('❌ Please upload a PDF file.')
      }
    }
  }

  const handleFileUpload = async (e) => {
    e.preventDefault()
    if (!file) return

    setUploading(true)
    setMessage('')

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await api.post('/skills/upload-resume', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      setMessage(`✅ Extracted ${response.data.added} new skills from your resume!`)
      setFile(null)
      await fetchSkills() // Refresh skills list in store
    } catch (error) {
      setMessage('❌ Failed to upload resume. Please try again.')
    } finally {
      setUploading(false)
    }
  }

  const handleAddSkill = async (e) => {
    e.preventDefault()
    if (!manualSkill.trim()) return

    setAddingSkill(true)
    setMessage('')

    try {
      await addSkill({
        skill_name: manualSkill,
        proficiency_level: skillLevel,
        source: 'manual'
      })
      setMessage(`✅ Skill "${manualSkill}" added successfully!`)
      setManualSkill('')
      setSkillLevel(50)
    } catch (error) {
      if (error.response?.status === 400) {
        setMessage(`⚠️ ${error.response.data.detail}`)
      } else {
        setMessage('❌ Failed to add skill. Please try again.')
      }
    } finally {
      setAddingSkill(false)
    }
  }

  const handleDeleteSkill = async (skillId) => {
    try {
      await deleteSkill(skillId)
    } catch (error) {
      console.error('Failed to delete skill:', error)
      setMessage('❌ Failed to delete skill.')
    }
  }

  const handleUpdateSkillProficiency = async (skillId, newLevel) => {
    try {
      await updateSkill(skillId, { proficiency_level: newLevel })
    } catch (error) {
      console.error('Failed to update skill:', error)
      setMessage('❌ Failed to update skill proficiency.')
    }
  }

const SkillItem = ({ skill, onDelete, onUpdate }) => {
  const [level, setLevel] = useState(skill.proficiency_level)
  
  useEffect(() => {
    setLevel(skill.proficiency_level)
  }, [skill.proficiency_level])

  const handleCommit = () => {
    if (level !== skill.proficiency_level) {
      onUpdate(skill.id, level)
    }
  }

  return (
    <div className="group flex flex-col gap-3 p-4 rounded-xl bg-card/50 border border-border hover:border-primary/30 transition-all">
      <div className="flex items-center justify-between">
        <span className="font-medium text-foreground">{skill.skill_name}</span>
        <div className="flex items-center gap-2">
          <span className="text-xs text-muted-foreground capitalize bg-secondary/50 px-2 py-1 rounded-md">{skill.source}</span>
          <button
            onClick={() => onDelete(skill.id)}
            className="p-1.5 text-muted-foreground hover:text-destructive hover:bg-destructive/10 rounded-lg transition-colors opacity-0 group-hover:opacity-100"
            title="Delete skill"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      </div>
      
      <div className="flex items-center gap-3">
        <input
            type="range"
            min="0"
            max="100"
            step="5"
            value={level}
            onChange={(e) => setLevel(parseInt(e.target.value))}
            onMouseUp={handleCommit}
            onTouchEnd={handleCommit}
            className="flex-1 h-2 bg-secondary rounded-lg appearance-none cursor-pointer accent-primary"
        />
        <span className="text-sm font-bold w-10 text-right tabular-nums">{level}%</span>
      </div>
    </div>
  )
}

  return (
    <div className="space-y-8 relative z-10">
      <SEO title="Profile | ARVIN.AI" />
      
      {/* Page Header */}
      <div className="flex flex-col gap-4">
        <button 
          onClick={() => window.history.back()} 
          className="text-sm text-muted-foreground hover:text-foreground flex items-center gap-2 transition-colors w-fit group"
        >
          <ArrowLeft className="w-4 h-4 group-hover:-translate-x-1 transition-transform" />
          Back to Dashboard
        </button>
        <div>
          <h1 className="text-3xl font-bold text-foreground">Your Profile</h1>
          <p className="text-muted-foreground mt-1">Manage your account and skills</p>
        </div>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* User Info Card */}
        <div className="lg:col-span-1 space-y-6">
          <GlassCard className="text-center relative overflow-hidden p-6" hoverEffect>
            {/* Background Glow */}
            <div className="absolute top-0 left-0 w-full h-32 bg-gradient-to-b from-primary/20 to-transparent pointer-events-none"></div>

            {!isEditing && (
              <button
                onClick={() => {
                  setEditForm({
                    full_name: user?.full_name || '',
                    target_role: user?.target_role || ''
                  })
                  setIsEditing(true)
                }}
                className="absolute top-4 right-4 p-2 text-muted-foreground hover:text-foreground hover:bg-secondary rounded-full transition-colors z-10"
                title="Edit Profile"
              >
                <Pencil className="w-4 h-4" />
              </button>
            )}

            <div className="relative w-24 h-24 mx-auto mb-4">
              <div className="absolute inset-0 bg-gradient-to-br from-primary to-secondary rounded-3xl blur-lg opacity-50"></div>
              <div className="relative w-full h-full bg-card border border-border rounded-3xl flex items-center justify-center text-foreground text-4xl font-bold shadow-xl">
                {(user?.full_name || user?.email || 'U').charAt(0).toUpperCase()}
              </div>
            </div>
            
            <h2 className="text-xl font-bold text-foreground">{user?.full_name || 'User'}</h2>
            <p className="text-muted-foreground text-sm mt-1">{user?.email}</p>
            
            <div className="space-y-4 pt-6 mt-6 border-t border-border text-left">
              {isEditing ? (
                <div className="space-y-4">
                  <div>
                    <label className="text-xs text-muted-foreground mb-1 block">Full Name</label>
                    <Input
                      value={editForm.full_name}
                      onChange={(e) => setEditForm({ ...editForm, full_name: e.target.value })}
                      placeholder="Enter your name"
                      className="bg-secondary/50 border-border text-foreground"
                    />
                  </div>
                  <div>
                    <label className="text-xs text-muted-foreground mb-1 block">Target Role 🎯</label>
                    <Input
                      value={editForm.target_role}
                      onChange={(e) => setEditForm({ ...editForm, target_role: e.target.value })}
                      placeholder="e.g. Senior Developer"
                      className="bg-secondary/50 border-border text-foreground"
                    />
                  </div>
                  <div className="flex gap-2 pt-2">
                    <Button 
                      variant="outline" 
                      className="flex-1" 
                      onClick={() => setIsEditing(false)}
                      disabled={isUpdating}
                    >
                      <X className="w-4 h-4 mr-2" /> Cancel
                    </Button>
                    <Button 
                      variant="glow"
                      className="flex-1" 
                      onClick={handleUpdateProfile}
                      isLoading={isUpdating}
                    >
                      <Save className="w-4 h-4 mr-2" /> Save
                    </Button>
                  </div>
                </div>
              ) : (
                <>
                  <div className="bg-secondary/30 rounded-xl p-4 border border-border/50">
                    <p className="text-xs text-muted-foreground mb-1">Full Name</p>
                    <p className="font-semibold text-foreground">{user?.full_name || 'Not set'}</p>
                  </div>
                  
                  <div className="bg-secondary/30 rounded-xl p-4 border border-border/50">
                    <p className="text-xs text-muted-foreground mb-1">Email Address</p>
                    <p className="font-semibold text-foreground break-all">{user?.email}</p>
                  </div>
                  
                  <div className="bg-secondary/30 rounded-xl p-4 border border-border/50">
                    <p className="text-xs text-muted-foreground mb-1">Target Role 🎯</p>
                    <p className="font-semibold text-foreground">{user?.target_role || 'Not set'}</p>
                  </div>
                </>
              )}
            </div>
          </GlassCard>
        </div>

        {/* Resume Upload & Manual Entry */}
        <div className="lg:col-span-2 space-y-6">
          <GlassCard className="p-5">
            <div className="flex items-center gap-4 mb-6">
              <div className="w-12 h-12 bg-primary/20 rounded-xl flex items-center justify-center text-primary border border-primary/30">
                <FileText className="w-6 h-6" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-foreground">AI Resume Scanner</h2>
                <p className="text-sm text-muted-foreground">Upload your resume to auto-extract skills</p>
              </div>
            </div>
            
            <form onSubmit={handleFileUpload} className="space-y-6">
              <div 
                className={`border-2 border-dashed rounded-2xl p-8 text-center transition-all duration-300 bg-card/30 group relative overflow-hidden ${
                  dragActive ? 'border-primary bg-primary/10 scale-[1.02]' : 'border-border hover:border-primary/50'
                }`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
              >
                <div className="absolute inset-0 bg-gradient-to-br from-primary/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
                
                <div className="relative z-10 mb-4">
                  <div className={`w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4 transition-transform duration-300 border border-border ${
                    dragActive ? 'bg-primary/20 scale-110' : 'bg-secondary/50 group-hover:scale-110'
                  }`}>
                    <Upload className={`w-8 h-8 ${dragActive ? 'text-primary animate-bounce' : 'text-primary'}`} />
                  </div>
                  <input
                    type="file"
                    accept=".pdf"
                    onChange={(e) => setFile(e.target.files[0])}
                    className="hidden"
                    id="resume-upload"
                  />
                  <label 
                    htmlFor="resume-upload" 
                    className="inline-block"
                  >
                    <Button type="button" variant="outline" onClick={() => document.getElementById('resume-upload').click()}>
                      Choose PDF File
                    </Button>
                  </label>
                  <p className="mt-2 text-xs text-muted-foreground">or drag and drop your file here</p>
                  {file && (
                    <div className="mt-4 inline-flex items-center gap-2 bg-primary/20 px-4 py-2 rounded-lg border border-primary/30 animate-fade-in">
                      <FileText className="w-4 h-4 text-primary" />
                      <span className="text-sm font-semibold text-primary">{file.name}</span>
                      <button 
                        type="button"
                        onClick={(e) => {
                          e.preventDefault()
                          setFile(null)
                        }}
                        className="ml-2 hover:text-destructive transition-colors"
                      >
                        <X className="w-3 h-3" />
                      </button>
                    </div>
                  )}
                </div>
                <p className="text-sm text-muted-foreground relative z-10">
                  Our AI will analyze your resume and automatically extract your skills
                </p>
              </div>
              
              <Button
                type="submit"
                disabled={!file || uploading}
                className="w-full"
                size="lg"
                variant="gradient"
                isLoading={uploading}
              >
                {uploading ? 'Analyzing Resume...' : 'Upload & Extract Skills'}
              </Button>
            </form>
          </GlassCard>

          {/* Skills Management */}
          <GlassCard className="p-5">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-4">
                <div className="w-12 h-12 bg-secondary/20 rounded-xl flex items-center justify-center text-secondary-foreground border border-secondary/30">
                  <CheckCircle className="w-6 h-6" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-foreground">Manage Skills</h2>
                  <p className="text-sm text-muted-foreground">Add, edit, or remove your skills</p>
                </div>
              </div>
              <Button variant="ghost" size="sm" onClick={fetchSkills} disabled={loadingSkills}>
                <RefreshCw className={`w-4 h-4 ${loadingSkills ? 'animate-spin' : ''}`} />
              </Button>
            </div>

            {/* Add Skill Form */}
            <form onSubmit={handleAddSkill} className="space-y-4 mb-8 p-4 bg-secondary/10 rounded-xl border border-border/50">
              <h3 className="text-sm font-semibold text-foreground">Add New Skill</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="md:col-span-2">
                  <Input
                    value={manualSkill}
                    onChange={(e) => setManualSkill(e.target.value)}
                    placeholder="e.g. Python, React, Project Management"
                    className="bg-secondary/30 border-border"
                  />
                </div>
                <div className="flex items-center gap-2">
                  <div className="flex-1">
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-muted-foreground">Level</span>
                      <span className="font-medium text-primary">{skillLevel}%</span>
                    </div>
                    <input
                      type="range"
                      min="0"
                      max="100"
                      step="10"
                      value={skillLevel}
                      onChange={(e) => setSkillLevel(parseInt(e.target.value))}
                      className="w-full h-2 bg-secondary rounded-lg appearance-none cursor-pointer accent-primary"
                    />
                  </div>
                  <Button
                    type="submit"
                    disabled={!manualSkill.trim() || addingSkill}
                    size="sm"
                    variant="outline"
                    isLoading={addingSkill}
                  >
                    Add
                  </Button>
                </div>
              </div>
            </form>

            {/* Skills List */}
            <div className="space-y-3 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
              {loadingSkills ? (
                <div className="text-center py-8 text-muted-foreground">Loading skills...</div>
              ) : skills.length === 0 ? (
                <div className="text-center py-8 text-muted-foreground">No skills added yet. Upload a resume or add manually.</div>
              ) : (
                skills.map((skill) => (
                  <SkillItem 
                    key={skill.id} 
                    skill={skill} 
                    onDelete={handleDeleteSkill} 
                    onUpdate={handleUpdateSkillProficiency} 
                  />
                ))
              )}
            </div>
          </GlassCard>
            
            {message && (
              <div className={`p-4 rounded-xl flex items-start gap-3 backdrop-blur-md border animate-fade-in ${
                message.includes('✅') 
                  ? 'bg-green-500/10 border-green-500/20 text-green-500' 
                  : message.includes('⚠️')
                  ? 'bg-yellow-500/10 border-yellow-500/20 text-yellow-500'
                  : 'bg-red-500/10 border-red-500/20 text-red-500'
              }`}>
                {message.includes('✅') ? <CheckCircle className="w-5 h-5 mt-0.5" /> : <AlertCircle className="w-5 h-5 mt-0.5" />}
                <div className="flex-1">
                  <p className="font-semibold">{message}</p>
                  {message.includes('✅') && (
                    <p className="text-sm mt-1 opacity-80">Check your dashboard to see the updates</p>
                  )}
                </div>
              </div>
            )}

            <div className="mt-8 pt-6 border-t border-border">
              <h3 className="font-semibold text-foreground mb-4 flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-primary" />
                How it works
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {[
                  { step: 1, title: 'Upload PDF', desc: 'Select your resume file', color: 'bg-primary/20 text-primary border-primary/30' },
                  { step: 2, title: 'AI Analysis', desc: 'Extract skills automatically', color: 'bg-secondary/20 text-secondary-foreground border-secondary/30' },
                  { step: 3, title: 'Get Results', desc: 'Skills added to profile', color: 'bg-green-500/20 text-green-500 border-green-500/30' }
                ].map((item) => (
                  <div key={item.step} className="flex items-start gap-3 p-3 rounded-xl bg-card/30 border border-border hover:bg-card/50 transition-colors">
                    <div className={`w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 font-bold text-sm border ${item.color}`}>
                      {item.step}
                    </div>
                    <div>
                      <p className="text-sm font-semibold text-foreground">{item.title}</p>
                      <p className="text-xs text-muted-foreground">{item.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
        </div>
      </div>
    </div>
  )
}
