<template>
  <div>
    <h2>我的课程</h2>
    <el-table :data="courses" v-loading="loading" style="margin-top: 15px">
      <el-table-column prop="code" label="课程代码" />
      <el-table-column prop="name" label="课程名称" />
      <el-table-column prop="credit" label="学分" />
      <el-table-column prop="teacher_name" label="授课教师" />
      <el-table-column prop="schedule_day" label="星期" />
      <el-table-column prop="schedule_time" label="时间" />
      <el-table-column prop="location" label="教室" />
      <el-table-column prop="status" label="状态">
        <template #default="scope">
          <el-tag :type="scope.row.status === 'enrolled' ? 'success' : 'info'">
            {{ scope.row.status === 'enrolled' ? '已选' : '已完成' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="scope">
          <el-button v-if="scope.row.status === 'enrolled'" size="small" type="danger" @click="dropCourse(scope.row.course_id)">退课</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const courses = ref([])
const loading = ref(false)

const dropCourse = async (id) => {
  await ElMessageBox.confirm('确定退选该课程吗？', '提示', { type: 'warning' })
  await request.post(`/enrollments/drop/${id}`)
  ElMessage.success('退课成功')
  loadData()
}

const loadData = async () => {
  loading.value = true
  courses.value = await request.get('/enrollments/my')
  loading.value = false
}

onMounted(loadData)
</script>
