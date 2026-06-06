import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: () => import('../views/Login.vue') },
  { path: '/register', component: () => import('../views/Register.vue') },
  {
    path: '/student',
    component: () => import('../views/student/Layout.vue'),
    meta: { requireAuth: true, role: 'student' },
    children: [
      { path: '', redirect: '/student/courses' },
      { path: 'courses', component: () => import('../views/student/CourseList.vue') },
      { path: 'my-courses', component: () => import('../views/student/MyCourses.vue') },
      { path: 'grades', component: () => import('../views/student/Grades.vue') },
      { path: 'transcript', component: () => import('../views/student/Transcript.vue') }
    ]
  },
  {
    path: '/teacher',
    component: () => import('../views/teacher/Layout.vue'),
    meta: { requireAuth: true, role: 'teacher' },
    children: [
      { path: '', redirect: '/teacher/courses' },
      { path: 'courses', component: () => import('../views/teacher/MyCourses.vue') },
      { path: 'courses/:id/students', component: () => import('../views/teacher/CourseStudents.vue') }
    ]
  },
  {
    path: '/admin',
    component: () => import('../views/admin/Layout.vue'),
    meta: { requireAuth: true, role: 'admin' },
    children: [
      { path: '', redirect: '/admin/dashboard' },
      { path: 'dashboard', component: () => import('../views/admin/Dashboard.vue') },
      { path: 'users', component: () => import('../views/admin/Users.vue') },
      { path: 'courses', component: () => import('../views/admin/Courses.vue') },
      { path: 'grade-unlock', component: () => import('../views/admin/GradeUnlock.vue') }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  if (to.meta.requireAuth && !userStore.token) {
    next('/login')
  } else if (to.meta.role && to.meta.role !== userStore.role) {
    next('/login')
  } else {
    next()
  }
})

export default router
