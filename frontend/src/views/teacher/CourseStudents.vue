<template>
  <div>
    <el-page-header @back="$router.back()" title="学生名单与成绩录入" />

    <el-tabs v-model="activeTab" style="margin-top: 20px">
      <el-tab-pane label="学生成绩" name="students">
        <el-table :data="students" style="margin-top: 20px">
          <el-table-column prop="student_id" label="学号" />
          <el-table-column prop="real_name" label="姓名" />
          <el-table-column prop="phone" label="电话" />
          <el-table-column prop="enrolled_at" label="选课时间" />
          <el-table-column label="成绩状态">
            <template #default="scope">
              <el-tag v-if="scope.row.grade_status === 'frozen'" type="success">已发布（冻结）</el-tag>
              <el-tag v-else-if="scope.row.grade_status === 'draft'" type="warning">暂存中</el-tag>
              <el-tag v-else type="info">未录入</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="grade" label="当前成绩" />
          <el-table-column label="操作" width="240">
            <template #default="scope">
              <el-button size="small" type="primary" @click="openGradeDialog(scope.row)">
                {{ scope.row.grade_status === 'frozen' ? '查看成绩' : '录入成绩' }}
              </el-button>
              <el-button
                v-if="scope.row.grade_status === 'frozen'"
                size="small"
                type="warning"
                @click="openUnlockDialog(scope.row)"
              >申请解锁</el-button>
              <el-button
                v-if="scope.row.grade_status === 'draft' && scope.row.total_score != null"
                size="small"
                type="success"
                @click="publishGrade(scope.row)"
              >确认发布</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="我的解锁申请" name="requests">
        <el-table :data="unlockRequests" v-loading="loadingRequests" style="margin-top: 20px">
          <el-table-column prop="student_name" label="学生姓名" />
          <el-table-column prop="course_name" label="课程" />
          <el-table-column prop="reason" label="申请原因" />
          <el-table-column label="状态">
            <template #default="scope">
              <el-tag v-if="scope.row.status === 'pending'" type="warning">待审批</el-tag>
              <el-tag v-else-if="scope.row.status === 'approved'" type="success">已通过</el-tag>
              <el-tag v-else type="danger">已拒绝</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="review_reason" label="审批意见" />
          <el-table-column prop="reviewer_name" label="审批人" />
          <el-table-column prop="reviewed_at" label="审批时间" />
          <el-table-column prop="created_at" label="申请时间" />
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="450px">
      <el-form :model="gradeForm" label-width="100px">
        <el-form-item label="平时成绩">
          <el-input-number v-model="gradeForm.regular_score" :min="0" :max="100" :disabled="isFrozen" />
        </el-form-item>
        <el-form-item label="期中成绩">
          <el-input-number v-model="gradeForm.midterm_score" :min="0" :max="100" :disabled="isFrozen" />
        </el-form-item>
        <el-form-item label="期末成绩">
          <el-input-number v-model="gradeForm.final_score" :min="0" :max="100" :disabled="isFrozen" />
        </el-form-item>
        <el-form-item v-if="isFrozen" label="提示">
          <el-alert type="warning" :closable="false" show-icon>
            该成绩已发布并冻结，如需修改请关闭窗口后点击"申请解锁"
          </el-alert>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button v-if="!isFrozen" type="primary" @click="saveDraft">暂存</el-button>
        <el-button v-if="!isFrozen && hasAnyScore" type="success" @click="saveAndPublish">保存并发布</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="unlockDialogVisible" title="申请成绩解锁" width="450px">
      <el-form :model="unlockForm" label-width="100px">
        <el-form-item label="学生姓名">
          <span>{{ unlockForm.student_name }}</span>
        </el-form-item>
        <el-form-item label="申请原因" required>
          <el-input v-model="unlockForm.reason" type="textarea" :rows="4" placeholder="请详细说明修改原因..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="unlockDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitUnlockRequest">提交申请</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import request from '../../api/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const courseId = route.params.id
const activeTab = ref('students')
const students = ref([])
const unlockRequests = ref([])
const loadingRequests = ref(false)

const dialogVisible = ref(false)
const unlockDialogVisible = ref(false)
const gradeForm = ref({})
const unlockForm = ref({})
const currentStudent = ref({})

const isFrozen = computed(() => currentStudent.value.grade_status === 'frozen')
const hasAnyScore = computed(() => {
  const f = gradeForm.value
  return f.regular_score != null || f.midterm_score != null || f.final_score != null
})
const dialogTitle = computed(() => isFrozen.value ? '查看成绩（已冻结）' : '录入成绩')

const openGradeDialog = (row) => {
  currentStudent.value = row
  gradeForm.value = {
    student_id: row.id,
    course_id: courseId,
    regular_score: row.regular_score ?? null,
    midterm_score: row.midterm_score ?? null,
    final_score: row.final_score ?? null,
    grade_id: row.grade_id
  }
  dialogVisible.value = true
}

const openUnlockDialog = (row) => {
  unlockForm.value = {
    grade_id: row.grade_id,
    student_name: row.real_name,
    reason: ''
  }
  unlockDialogVisible.value = true
}

const saveDraft = async () => {
  await request.post('/grades/save', gradeForm.value)
  ElMessage.success('成绩暂存成功')
  dialogVisible.value = false
  loadData()
}

const saveAndPublish = async () => {
  const saved = await request.post('/grades/save', gradeForm.value)
  await request.post('/grades/publish', { grade_id: saved.id })
  ElMessage.success('成绩已发布并冻结')
  dialogVisible.value = false
  loadData()
}

const publishGrade = async (row) => {
  try {
    await ElMessageBox.confirm(
      '确认发布后成绩将被冻结，学生可立即查看。是否继续？',
      '发布确认',
      { type: 'warning', confirmButtonText: '确认发布', cancelButtonText: '取消' }
    )
    await request.post('/grades/publish', { grade_id: row.grade_id })
    ElMessage.success('成绩已发布并冻结')
    loadData()
  } catch (e) {}
}

const submitUnlockRequest = async () => {
  if (!unlockForm.value.reason?.trim()) {
    ElMessage.warning('请填写申请原因')
    return
  }
  await request.post('/grades/unlock-request', {
    grade_id: unlockForm.value.grade_id,
    reason: unlockForm.value.reason
  })
  ElMessage.success('解锁申请已提交，等待管理员审批')
  unlockDialogVisible.value = false
  loadUnlockRequests()
}

const loadData = async () => {
  students.value = await request.get(`/teacher/courses/${courseId}/students`)
}

const loadUnlockRequests = async () => {
  loadingRequests.value = true
  try {
    unlockRequests.value = await request.get('/grades/unlock-requests/my')
  } finally {
    loadingRequests.value = false
  }
}

onMounted(() => {
  loadData()
  loadUnlockRequests()
})
</script>
