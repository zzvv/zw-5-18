<template>
  <div>
    <el-page-header @back="$router.back()" title="学生名单与成绩录入" />
    <el-table :data="students" style="margin-top: 20px">
      <el-table-column prop="student_id" label="学号" />
      <el-table-column prop="real_name" label="姓名" />
      <el-table-column prop="phone" label="电话" />
      <el-table-column prop="enrolled_at" label="选课时间" />
      <el-table-column prop="grade" label="当前成绩" />
      <el-table-column label="操作" width="120">
        <template #default="scope">
          <el-button size="small" type="primary" @click="openGradeDialog(scope.row)">录入成绩</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="录入成绩" width="400px">
      <el-form :model="gradeForm" label-width="100px">
        <el-form-item label="平时成绩"><el-input-number v-model="gradeForm.regular_score" :min="0" :max="100" /></el-form-item>
        <el-form-item label="期中成绩"><el-input-number v-model="gradeForm.midterm_score" :min="0" :max="100" /></el-form-item>
        <el-form-item label="期末成绩"><el-input-number v-model="gradeForm.final_score" :min="0" :max="100" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveGrade">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import request from '../../api/request'
import { ElMessage } from 'element-plus'

const route = useRoute()
const courseId = route.params.id
const students = ref([])
const dialogVisible = ref(false)
const gradeForm = ref({})
const currentStudent = ref({})

const openGradeDialog = (row) => {
  currentStudent.value = row
  gradeForm.value = { student_id: row.id, course_id: courseId, regular_score: null, midterm_score: null, final_score: null }
  dialogVisible.value = true
}

const saveGrade = async () => {
  await request.post('/grades', gradeForm.value)
  ElMessage.success('成绩录入成功')
  dialogVisible.value = false
  loadData()
}

const loadData = async () => {
  students.value = await request.get(`/teacher/courses/${courseId}/students`)
}

onMounted(loadData)
</script>
