import api from './axios'

export const noteService = {
  getNote: async (videoId) => {
    try {
      const response = await api.get(`/notes-rich/${videoId}`)
      return response.data
    } catch (error) {
      if (error.response && error.response.status === 404) {
        return null
      }
      throw error
    }
  },

  saveNote: async (videoId, content) => {
    // Try to update first, if 404 then create (or let backend handle upsert if implemented)
    // Our backend PUT handles upsert, so we can just use PUT
    const response = await api.put(`/notes-rich/${videoId}`, { video_id: videoId, content })
    return response.data
  },

  uploadImage: async (file) => {
    const formData = new FormData()
    formData.append('file', file)
    const response = await api.post('/notes-rich/upload-image', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    return response.data
  },

  exportMarkdown: async (videoId, content) => {
    const response = await api.post('/notes-rich/export/markdown', { video_id: videoId, content }, {
      responseType: 'blob'
    })
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `note_${videoId}.md`)
    document.body.appendChild(link)
    link.click()
    link.remove()
  },

  exportPDF: async (videoId, content) => {
    const response = await api.post('/notes-rich/export/pdf', { video_id: videoId, content }, {
      responseType: 'blob'
    })
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `note_${videoId}.pdf`)
    document.body.appendChild(link)
    link.click()
    link.remove()
  }
}
