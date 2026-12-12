<template>
  <div>
    <el-card shadow="never">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span>行为事件</span>
          <div>
            <el-input v-model="sessionId" placeholder="会话 ID" style="width:120px;margin-right:8px" />
            <el-button @click="load">查询</el-button>
          </div>
        </div>
      </template>

      <el-table :data="events" stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="event_type" label="类型" width="90">
          <template #default="{ row }">
            <el-tag :type="row.event_type === 'pickup' ? 'warning' : 'success'" size="small">
              {{ row.event_type === 'pickup' ? '拿取' : '放回' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="product_name" label="商品" width="110">
          <template #default="{ row }">{{ row.product_name || row.product_id }}</template>
        </el-table-column>
        <el-table-column prop="visual_global_id" label="视觉全局号" width="120" />
        <el-table-column prop="username" label="账号" width="100">
          <template #default="{ row }">{{ row.username || '-' }}</template>
        </el-table-column>
        <el-table-column prop="confidence" label="置信度" width="90">
          <template #default="{ row }">{{ row.confidence?.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="event_status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag
              :type="row.event_status === 'confirmed' ? 'success' : row.event_status === 'cancelled' ? 'info' : 'warning'"
              size="small">
              {{ { pending: '待确认', confirmed: '已确认', cancelled: '已撤销' }[row.event_status] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" />
        <el-table-column label="操作" width="160">
          <template #default="{ row }">
            <template v-if="row.event_status === 'pending'">
              <el-button size="small" type="success" @click="handleConfirm(row.id, 'confirm')">确认</el-button>
              <el-button size="small" type="danger" @click="handleConfirm(row.id, 'cancel')">撤销</el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getEvents, confirmEvent } from '../api/index.js'
import { ElMessage } from 'element-plus'

const events = ref([])
const loading = ref(false)
const sessionId = ref('')  // 空 = 查询全部事件

async function load() {
  loading.value = true
  try {
    const res = await getEvents(sessionId.value || undefined)
    events.value = res.data
  } catch (e) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

onMounted(load)

async function handleConfirm(id, action) {
  try {
    await confirmEvent(id, action)
    ElMessage.success(action === 'confirm' ? '已确认' : '已撤销')
    load()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}
</script>
