<template>
  <div>
    <h2>可选课程</h2>
    <el-table :data="courses" v-loading="loading" style="margin-top: 15px">
      <el-table-column prop="code" label="课程代码" width="100" />
      <el-table-column prop="name" label="课程名称" />
      <el-table-column prop="credit" label="学分" width="80" />
      <el-table-column prop="teacher_name" label="授课教师" />
      <el-table-column prop="schedule_day" label="星期" />
      <el-table-column prop="schedule_time" label="时间" />
      <el-table-column prop="location" label="教室" />
      <el-table-column prop="enrolled" label="已选/容量">
        <template #default="scope">
          {{ scope.row.enrolled }}/{{ scope.row.capacity }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态">
        <template #default="scope">
          <el-tag :type="scope.row.status === 'open' ? 'success' : 'danger'">
            {{ scope.row.status === 'open' ? '可选' : scope.row.status === 'full' ? '已满' : '关闭' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="100">
        <template #default="scope">
          <el-button v-if="scope.row.status === 'open'" type="primary" size="small" @click="enroll(scope.row.id)">选课</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage } from 'element-plus'

const courses = ref([])
const loading = ref(false)

const enroll = async (id) => {
  await request.post(`/enrollments/enroll/${id}`)
  ElMessage.success('选课成功')
  loadData()
}

const loadData = async () => {
  loading.value = true
  courses.value = await request.get('/courses')
  loading.value = false
}

onMounted(loadData)
</script>
