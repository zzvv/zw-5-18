<template>
  <div>
    <h2>成绩查询</h2>
    <el-table :data="grades" v-loading="loading" style="margin-top: 15px">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="course_id" label="课程ID" />
      <el-table-column prop="regular_score" label="平时成绩" />
      <el-table-column prop="midterm_score" label="期中成绩" />
      <el-table-column prop="final_score" label="期末成绩" />
      <el-table-column prop="total_score" label="总评成绩" />
      <el-table-column prop="gpa" label="绩点" />
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'

const grades = ref([])
const loading = ref(false)

onMounted(async () => {
  loading.value = true
  grades.value = await request.get('/grades/my')
  loading.value = false
})
</script>
