<template>
  <div>
    <h2 style="margin-bottom: 15px">成绩解锁审批</h2>

    <el-tabs v-model="activeTab" @tab-change="loadData">
      <el-tab-pane label="待审批" name="pending" />
      <el-tab-pane label="已通过" name="approved" />
      <el-tab-pane label="已拒绝" name="rejected" />
      <el-tab-pane label="全部" name="" />
    </el-tabs>

    <el-table :data="requests" v-loading="loading" style="margin-top: 15px">
      <el-table-column prop="student_name" label="学生姓名" width="120" />
      <el-table-column prop="course_name" label="课程" width="150" />
      <el-table-column prop="requester_name" label="申请人" width="120" />
      <el-table-column prop="reason" label="申请原因" min-width="200" show-overflow-tooltip />
      <el-table-column label="状态" width="100">
        <template #default="scope">
          <el-tag v-if="scope.row.status === 'pending'" type="warning">待审批</el-tag>
          <el-tag v-else-if="scope.row.status === 'approved'" type="success">已通过</el-tag>
          <el-tag v-else type="danger">已拒绝</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="review_reason" label="审批意见" min-width="150" show-overflow-tooltip />
      <el-table-column prop="reviewer_name" label="审批人" width="100" />
      <el-table-column prop="reviewed_at" label="审批时间" width="170" />
      <el-table-column prop="created_at" label="申请时间" width="170" />
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="scope">
          <template v-if="scope.row.status === 'pending'">
            <el-button size="small" type="success" @click="openReview(scope.row, true)">通过</el-button>
            <el-button size="small" type="danger" @click="openReview(scope.row, false)">拒绝</el-button>
          </template>
          <el-button v-else size="small" @click="viewDetail(scope.row)">详情</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="reviewDialogVisible" :title="reviewTitle" width="500px">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="学生姓名">{{ currentReq.student_name }}</el-descriptions-item>
        <el-descriptions-item label="课程">{{ currentReq.course_name }}</el-descriptions-item>
        <el-descriptions-item label="申请人">{{ currentReq.requester_name }}</el-descriptions-item>
        <el-descriptions-item label="申请原因">{{ currentReq.reason }}</el-descriptions-item>
        <el-descriptions-item label="申请时间">{{ currentReq.created_at }}</el-descriptions-item>
      </el-descriptions>
      <el-form :model="reviewForm" label-width="100px" style="margin-top: 20px">
        <el-form-item label="审批意见">
          <el-input v-model="reviewForm.review_reason" type="textarea" :rows="4" :placeholder="reviewApproved ? '请填写通过说明（选填）' : '请填写拒绝原因'" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reviewDialogVisible = false">取消</el-button>
        <el-button :type="reviewApproved ? 'success' : 'danger'" @click="submitReview">
          {{ reviewApproved ? '确认通过' : '确认拒绝' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage } from 'element-plus'

const activeTab = ref('pending')
const requests = ref([])
const loading = ref(false)

const reviewDialogVisible = ref(false)
const currentReq = ref({})
const reviewApproved = ref(true)
const reviewForm = ref({ review_reason: '' })

const reviewTitle = () => reviewApproved.value ? '审批通过' : '审批拒绝'

const loadData = async () => {
  loading.value = true
  try {
    const params = activeTab.value ? { status: activeTab.value } : {}
    requests.value = await request.get('/admin/grade-unlock-requests', { params })
  } finally {
    loading.value = false
  }
}

const openReview = (row, approved) => {
  currentReq.value = row
  reviewApproved.value = approved
  reviewForm.value = { review_reason: '' }
  reviewDialogVisible.value = true
}

const viewDetail = (row) => {
  currentReq.value = row
  reviewApproved.value = row.status === 'approved'
  reviewForm.value = { review_reason: row.review_reason }
  reviewDialogVisible.value = true
}

const submitReview = async () => {
  await request.post('/admin/grade-unlock-requests/review', {
    request_id: currentReq.value.id,
    approved: reviewApproved.value,
    review_reason: reviewForm.value.review_reason
  })
  ElMessage.success(reviewApproved.value ? '已通过解锁申请' : '已拒绝解锁申请')
  reviewDialogVisible.value = false
  loadData()
}

onMounted(loadData)
</script>
