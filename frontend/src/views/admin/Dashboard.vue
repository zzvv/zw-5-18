<template>
  <div>
    <h2>数据看板</h2>
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="6"><el-card><div class="stat-label">学生数</div><div class="stat-value">{{ stats.student_count }}</div></el-card></el-col>
      <el-col :span="6"><el-card><div class="stat-label">教师数</div><div class="stat-value">{{ stats.teacher_count }}</div></el-card></el-col>
      <el-col :span="6"><el-card><div class="stat-label">课程数</div><div class="stat-value">{{ stats.course_count }}</div></el-card></el-col>
      <el-col :span="6"><el-card><div class="stat-label">选课数</div><div class="stat-value">{{ stats.enrollment_count }}</div></el-card></el-col>
    </el-row>
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="6"><el-card><div class="stat-label">今日选课</div><div class="stat-value">{{ stats.today_enrollments }}</div></el-card></el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'

const stats = ref({})
onMounted(async () => {
  stats.value = await request.get('/admin/stats')
})
</script>

<style scoped>
.stat-label { font-size: 14px; color: #666; margin-bottom: 10px; }
.stat-value { font-size: 28px; font-weight: bold; color: #667eea; }
</style>
