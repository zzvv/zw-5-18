<template>
  <div>
    <h2>用户管理</h2>
    <el-radio-group v-model="filterRole" @change="loadData" style="margin: 15px 0">
      <el-radio-button label="">全部</el-radio-button>
      <el-radio-button label="student">学生</el-radio-button>
      <el-radio-button label="teacher">教师</el-radio-button>
      <el-radio-button label="admin">管理员</el-radio-button>
    </el-radio-group>
    <el-table :data="users">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="real_name" label="姓名" />
      <el-table-column prop="student_id" label="学号/工号" />
      <el-table-column prop="phone" label="电话" />
      <el-table-column prop="role" label="角色" />
      <el-table-column prop="is_active" label="状态">
        <template #default="scope">
          <el-tag :type="scope.row.is_active ? 'success' : 'danger'">{{ scope.row.is_active ? '正常' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="注册时间" />
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'

const users = ref([])
const filterRole = ref('')

const loadData = async () => {
  const params = filterRole.value ? `?role=${filterRole.value}` : ''
  users.value = await request.get('/admin/users' + params)
}

onMounted(loadData)
</script>
