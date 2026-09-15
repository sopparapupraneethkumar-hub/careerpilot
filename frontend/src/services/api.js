import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  timeout: 12000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request Interceptor: Attach JWT Bearer Token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('careerpilot_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response Interceptor: Handle Auth Errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      const currentPath = window.location.pathname;
      if (currentPath !== '/login' && currentPath !== '/register' && currentPath !== '/') {
        localStorage.removeItem('careerpilot_token');
        localStorage.removeItem('careerpilot_user');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data) => api.post('/auth/register/', data),
  login: (data) => api.post('/auth/login/', data),
  getMe: () => api.get('/auth/me/'),
  logout: () => api.post('/auth/logout/'),
  healthCheck: () => api.get('/health/'),
};

export const profileAPI = {
  getProfile: () => api.get('/profile/'),
  updateProfile: (data) => api.patch('/profile/', data),
  getPreferences: () => api.get('/preferences/'),
  updatePreferences: (data) => api.patch('/preferences/', data),
  getSkillsTaxonomy: () => api.get('/skills/taxonomy/'),
};

export const resumeAPI = {
  uploadResume: (formData) => api.post('/resumes/upload/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
  getResumes: () => api.get('/resumes/'),
  getResumeDetail: (id) => api.get(`/resumes/${id}/`),
  updateResumeData: (id, data) => api.patch(`/resumes/${id}/`, data),
  deleteResume: (id) => api.delete(`/resumes/${id}/`),
  syncToProfile: (id) => api.post(`/resumes/${id}/sync-to-profile/`),
  getJobFitAnalysis: (jobId) => api.get('/resumes/fit-analysis/', { params: { job_id: jobId } }),
};

export const jobsAPI = {
  getJobs: (params) => api.get('/jobs/', { params }),
  getJobDetail: (id) => api.get(`/jobs/${id}/`),
  searchJobsLive: (data) => api.post('/jobs/search/', data),
  importManualJob: (data) => api.post('/jobs/import/', data),
  importUrlJob: (data) => api.post('/jobs/from-url/', data),
  saveJob: (id) => api.post(`/jobs/${id}/save/`),
  unsaveJob: (id) => api.delete(`/jobs/${id}/save/`),
  compareJobs: (jobIds) => api.post('/jobs/compare/', { job_ids: jobIds }),
};

export const recommendationsAPI = {
  getRecommendations: () => api.get('/recommendations/'),
  getJobMatchScore: (jobId) => api.get(`/recommendations/jobs/${jobId}/match/`),
};

export const skillGapsAPI = {
  getDashboardSkillGaps: () => api.get('/skill-gaps/'),
  getJobSkillGaps: (jobId) => api.get(`/skill-gaps/jobs/${jobId}/`),
};

export const applicationsAPI = {
  getApplications: () => api.get('/applications/'),
  createApplication: (data) => api.post('/applications/', data),
  getApplicationDetail: (id) => api.get(`/applications/${id}/`),
  updateApplication: (id, data) => api.patch(`/applications/${id}/`, data),
  deleteApplication: (id) => api.delete(`/applications/${id}/`),
};

export const interviewsAPI = {
  getInterviewPrep: (jobId) => api.get(`/interviews/jobs/${jobId}/`),
  updatePracticeProgress: (jobId, practicedIndexes, totalQuestions) =>
    api.post(`/interviews/jobs/${jobId}/progress/`, {
      practiced_indexes: practicedIndexes,
      total_questions: totalQuestions,
    }),
};

export const aiAPI = {
  analyzeJob: (jobId) => api.post('/ai/job-analysis/', { job_id: jobId }),
  optimizeResume: (jobId, resumeId) => api.post('/ai/resume-analysis/', { job_id: jobId, resume_id: resumeId }),
  tailorResume: (data) => api.post('/ai/resume/tailor/', data),
  generateCoverLetter: (jobId, resumeId) => api.post('/ai/cover-letter/', { job_id: jobId, resume_id: resumeId }),
  generateOutreach: (data) => api.post('/ai/outreach/generate/', data),
  generateInterviewPrep: (jobId) => api.post('/ai/interview-prep/', { job_id: jobId }),
  evaluateMockInterview: (data) => api.post('/ai/interview/evaluate/', data),
  simulateSkills: (data) => api.post('/ai/skill-gaps/simulate/', data),
  sendChatMessage: (message, conversationId, currentJobId) =>
    api.post('/ai/career-chat/', { message, conversation_id: conversationId, current_job_id: currentJobId }),
  getConversations: () => api.get('/ai/conversations/'),
  getAuditLogs: () => api.get('/ai/audit-logs/'),
};

export const dashboardAPI = {
  getStats: () => api.get('/dashboard/stats/'),
  getDailyBriefing: () => api.get('/dashboard/daily-briefing/'),
  getCareerReadiness: () => api.get('/dashboard/career-readiness/'),
};

export default api;
