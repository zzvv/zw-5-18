<template>
  <div>
    <h2>课程管理</h2>
    <el-button type="primary" @click="openDialog()" style="margin-top: 15px">新增课程</el-button>
    <el-table :data="courses" style="margin-top: 15px">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="code" label="课程代码" />
      <el-table-column prop="name" label="课程名称" />
      <el-table-column prop="credit" label="学分" />
      <el-table-column prop="capacity" label="容量" />
      <el-table-column prop="enrolled" label="已选" />
      <el-table-column prop="teacher_name" label="授课教师" />
      <el-table-column prop="schedule_day" label="星期" />
      <el-table-column prop="schedule_time" label="时间" />
      <el-table-column prop="status" label="状态">
        <template #default="scope">
          <el-tag :type="scope.row.status === 'open' ? 'success' : scope.row.status === 'full' ? 'warning' : 'danger'">{{ scope.row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="scope">
          <el-button size="small" @click="openDialog(scope.row)">编辑</el-button>
          <el-button size="small" type="danger" @click="remove(scope.row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑课程' : '新增课程'" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="课程代码"><el-input v-model="form.code" /></el-form-item>
        <el-form-item label="课程名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="学分"><el-input-number v-model="form.credit" :min="0.5" :max="10" :precision="1" /></el-form-item>
        <el-form-item label="容量"><el-input-number v-model="form.capacity" :min="1" /></el-form-item>
        <el-form-item label="教师">
          <el-select v-model="form.teacher_id">
            <el-option v-for="t in teachers" :key="t.id" :label="t.real_name" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="星期"><el-input v-model="form.schedule_day" placeholder="如：周一" /></el-form-item>
        <el-form-item label="时间"><el-input v-model="form.schedule_time" placeholder="如：08:00-09:40" /></el-form-item>
        <el-form-item label="教室"><el-input v-model="form.location" /></el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status">
            <el-option label="可选" value="open" />
            <el-option label="已满" value="full" />
            <el-option label="关闭" value="closed" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const courses = ref([])
const teachers = ref([])
const dialogVisible = ref(false)
const form = ref({ status: 'open', credit: 2.0, capacity: 50 })

const openDialog = (row = {}) => {
  form.value = { status: 'open', credit: 2.0, capacity: 50, ...row }
  dialogVisible.value = true
}

const save = async () => {
  if (form.value.id) {
    await request.put(`/courses/${form.value.id}`, form.value)
  } else {
    await request.post('/courses', form.value)
  }
  ElMessage.success('保存成功')
  dialogVisible.value = false
  loadData()
}

const remove = async (id) => {
  await ElMessageBox.confirm('确定删除吗？', '提示', { type: 'warning' })
  await request.delete(`/courses/${id}`)
  ElMessage.success('删除成功')
  loadData()
}

const loadData = async () => {
  courses.value = await request.get('/courses')
  teachers.value = await request.get('/admin/users?role=teacher')
}

onMounted(loadData)
</script>
