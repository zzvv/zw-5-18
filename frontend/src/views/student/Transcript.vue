<template>
  <div>
    <h2>成绩单</h2>
    <el-card style="margin-top: 20px">
      <div class="transcript-header">
        <p><strong>姓名：</strong>{{ transcript.student_name }}</p>
        <p><strong>学号：</strong>{{ transcript.student_id }}</p>
        <p><strong>总学分：</strong>{{ transcript.total_credits }}</p>
        <p><strong>平均绩点：</strong>{{ transcript.gpa }}</p>
      </div>
      <el-table :data="transcript.courses" style="margin-top: 20px">
        <el-table-column prop="course_name" label="课程名称" />
        <el-table-column prop="credit" label="学分" />
        <el-table-column prop="total_score" label="总评成绩" />
        <el-table-column prop="gpa" label="绩点" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'

const transcript = ref({ student_name: '', student_id: '', total_credits: 0, gpa: 0, courses: [] })

onMounted(async () => {
  transcript.value = await request.get('/grades/transcript')
})
</script>

<style scoped>
.transcript-header p { margin: 8px 0; font-size: 14px; }
</style>
