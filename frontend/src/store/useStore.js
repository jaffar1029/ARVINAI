import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import api from '../api/axios'

const useStore = create(
  persist(
    (set) => ({
      // Auth state
      isAuthenticated: false,
      user: null,
      token: null,

      // Actions
      login: async (email, password) => {
        try {
          const formData = new URLSearchParams()
          formData.append('username', email)
          formData.append('password', password)
          
          const response = await api.post('/auth/token', formData, {
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
          })
          
          const { access_token, user } = response.data
          localStorage.setItem('token', access_token)
          set({ isAuthenticated: true, token: access_token, user })
          return user
        } catch (error) {
          throw error
        }
      },

      register: async (userData) => {
        try {
          const response = await api.post('/auth/register', userData)
          // After register, usually we want to login automatically or ask user to login
          // For now, let's assume we need to login separately or the backend returns a token
          // If backend returns token on register:
          if (response.data.access_token) {
             const { access_token, user } = response.data
             localStorage.setItem('token', access_token)
             set({ isAuthenticated: true, token: access_token, user })
          }
          return response.data
        } catch (error) {
          throw error
        }
      },

      // Set auth manually
      setAuth: (user, token) => set({ 
        isAuthenticated: true, 
        user, 
        token 
      }),

      // Update user data
      updateUser: (user) => set({ user }),

      // Logout
      logout: () => {
        localStorage.removeItem('token')
        set({ 
          isAuthenticated: false, 
          user: null, 
          token: null,
          learningPath: null,
          assessments: [],
          skills: [],
          modules: [],
          videoProgress: {}
        })
      },

      // Skills state
      skills: [],
      setSkills: (skills) => set({ skills }),

      fetchSkills: async () => {
        try {
          const response = await api.get('/skills/')
          set({ skills: response.data })
          return response.data
        } catch (error) {
          console.error('Failed to fetch skills', error)
          throw error
        }
      },

      addSkill: async (skillData) => {
        try {
          const response = await api.post('/skills/', skillData)
          set((state) => ({ skills: [...state.skills, response.data] }))
          return response.data
        } catch (error) {
          console.error('Failed to add skill', error)
          throw error
        }
      },

      deleteSkill: async (skillId) => {
        try {
          await api.delete(`/skills/${skillId}`)
          set((state) => ({ skills: state.skills.filter(s => s.id !== skillId) }))
        } catch (error) {
          console.error('Failed to delete skill', error)
          throw error
        }
      },

      updateSkill: async (skillId, updateData) => {
        try {
          const response = await api.put(`/skills/${skillId}`, updateData)
          set((state) => ({
            skills: state.skills.map(s => s.id === skillId ? response.data : s)
          }))
          return response.data
        } catch (error) {
          console.error('Failed to update skill', error)
          throw error
        }
      },

      // Learning path state
      learningPath: null,
      setLearningPath: (learningPath) => set({ learningPath }),

      fetchLearningPath: async () => {
        try {
          const response = await api.get('/learning-paths/')
          if (Array.isArray(response.data) && response.data.length > 0) {
            set({ learningPath: response.data[0] })
            return response.data[0]
          }
          set({ learningPath: null })
          return null
        } catch (error) {
          console.error('Failed to fetch learning path', error)
          throw error
        }
      },

      generateLearningPath: async (targetRole, missingSkills = [], forceRegenerate = false) => {
        try {
            const response = await api.post('/learning-paths/generate', { 
              target_role: targetRole,
              missing_skills: missingSkills,
              force_regenerate: forceRegenerate
            })
            set({ learningPath: response.data })
            return response.data
        } catch (error) {
            console.error('Failed to generate learning path', error)
            throw error
        }
      },

      // Assessments state
      assessments: [],
      setAssessments: (assessments) => set({ assessments }),
      
      fetchAssessments: async () => {
        try {
            const response = await api.get('/assessments/')
            set({ assessments: response.data })
            return response.data
        } catch (error) {
            console.error('Failed to fetch assessments', error)
            throw error
        }
      },

      generateAssessment: async (skillName, difficulty) => {
        try {
            const response = await api.post('/assessments/generate', { skill_name: skillName, difficulty })
            return response.data
        } catch (error) {
            console.error('Failed to generate assessment', error)
            throw error
        }
      },

      submitAssessment: async (assessmentId, answers) => {
        try {
            const response = await api.post(`/assessments/${assessmentId}/submit`, answers)
            return response.data
        } catch (error) {
            console.error('Failed to submit assessment', error)
            throw error
        }
      },

      // Video progress state
      videoProgress: {},
      updateVideoProgress: (videoId, progress) => set((state) => ({
        videoProgress: {
          ...state.videoProgress,
          [videoId]: progress
        }
      })),

      // Learning Modules State
      modules: [],
      fetchModules: async (roadmapId) => {
        try {
          const response = await api.get(`/learning/modules/${roadmapId}`)
          const modulesWithCategories = response.data.map(mod => ({
            ...mod,
            videos: mod.items.filter(i => i.type === 'video'),
            readings: mod.items.filter(i => ['article', 'pdf', 'documentation', 'tutorial'].includes(i.type))
          }))
          set({ modules: modulesWithCategories })
          return modulesWithCategories
        } catch (error) {
          console.error('Failed to fetch modules', error)
          throw error
        }
      },

      updateItemProgress: async (moduleId, itemId, watchedSeconds, isCompleted) => {
        try {
          // Optimistic update
          set((state) => {
            const newModules = state.modules.map(mod => {
              if (mod.id !== moduleId) return mod
              const newItems = mod.items.map(item => {
                  if (item.id !== itemId) return item
                  return {
                    ...item,
                    progress: { watched_seconds: watchedSeconds, completed: isCompleted }
                  }
                })
              return {
                ...mod,
                items: newItems,
                videos: newItems.filter(i => i.type === 'video'),
                readings: newItems.filter(i => ['article', 'pdf', 'documentation', 'tutorial'].includes(i.type))
              }
            })
            return { modules: newModules }
          })

          await api.post(`/learning/modules/${moduleId}/items/${itemId}/progress`, {
            watched_seconds: watchedSeconds,
            is_completed: isCompleted
          })
        } catch (error) {
          console.error('Failed to update progress', error)
        }
      },

      unlockNextModule: async (moduleId) => {
        try {
          await api.post(`/learning/modules/${moduleId}/unlock-next`)
          // Refresh modules to get updated lock status
          const state = useStore.getState()
          if (state.learningPath) {
             await state.fetchModules(state.learningPath.id)
          }
        } catch (error) {
          console.error('Failed to unlock next module', error)
        }
      },

      // Real-time updates
      addModule: (module) => set((state) => {
        if (state.modules.find(m => m.id === module.id)) return state
        return { modules: [...state.modules, { ...module, videos: [], readings: [] }] }
      }),

      addModuleItem: (moduleId, item) => set((state) => ({
        modules: state.modules.map(mod => {
          if (mod.id !== moduleId) return mod
          // Check if item exists
          if (mod.items.find(i => i.id === item.id)) return mod
          
          const newItems = [...mod.items, item]
          return {
            ...mod,
            items: newItems,
            videos: newItems.filter(i => i.type === 'video'),
            readings: newItems.filter(i => ['article', 'pdf', 'documentation', 'tutorial'].includes(i.type))
          }
        })
      })),

      generateModuleContent: async (moduleId) => {
        try {
            // We don't have a direct endpoint for this in the store yet, 
            // but we can trigger it via a new endpoint or just rely on the backend check.
            // Actually, let's add a specific endpoint for manual generation trigger if needed.
            // For now, we can use the 'unlock-next' endpoint trick or just call the module endpoint again?
            // No, let's add a proper endpoint in backend or use the existing mechanism.
            // The backend has `generate_module_content` as a background task.
            // Let's add a manual trigger endpoint in backend first?
            // Or just assume the user will wait.
            // Let's add a simple endpoint to retry generation.
            await api.post(`/learning/modules/${moduleId}/generate`)
        } catch (error) {
            console.error('Failed to generate content', error)
            throw error
        }
      },
    }),
    {
      name: 'skillgap-storage',
    }
  )
)

export { useStore }
