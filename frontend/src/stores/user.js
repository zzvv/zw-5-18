import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const username = ref(localStorage.getItem('username') || '')
  const role = ref(localStorage.getItem('role') || '')
  const realName = ref(localStorage.getItem('realName') || '')

  function setUser(data) {
    token.value = data.token
    username.value = data.user.username
    role.value = data.user.role
    realName.value = data.user.real_name || data.user.username
    localStorage.setItem('token', data.token)
    localStorage.setItem('username', data.user.username)
    localStorage.setItem('role', data.user.role)
    localStorage.setItem('realName', data.user.real_name || data.user.username)
  }

  function logout() {
    token.value = ''
    username.value = ''
    role.value = ''
    realName.value = ''
    localStorage.clear()
  }

  return { token, username, role, realName, setUser, logout }
})
