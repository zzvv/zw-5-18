<template>
  <div>
    <h2>我的课程</h2>
    <el-table :data="courses" style="margin-top: 15px">
      <el-table-column prop="code" label="课程代码" />
      <el-table-column prop="name" label="课程名称" />
      <el-table-column prop="credit" label="学分" />
      <el-table-column prop="capacity" label="容量" />
      <el-table-column prop="enrolled" label="已选人数" />
      <el-table-column prop="schedule_day" label="星期" />
      <el-table-column prop="schedule_time" label="时间" />
      <el-table-column label="操作" width="180">
        <template #default="scope">
          <el-button size="small" type="primary" @click="$router.push(`/teacher/courses/${scope.row.id}/students`)">学生名单</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'

const courses = ref([])
onMounted(async () => {
  courses.value = await request.get('/teacher/courses')
})
</script>
