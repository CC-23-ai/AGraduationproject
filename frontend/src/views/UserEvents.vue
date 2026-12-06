<template>
  <div>
    <el-card shadow="never">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span>待确认事件</span>
          <el-button size="small" @click="load" :loading="loading">刷新</el-button>
        </div>
      </template>

      <el-empty v-if="!events.length" description="暂无待确认事件" />

      <div v-for="ev in events" :key="ev.id" class="event-card">
        <div class="event-info">
          <el-tag :type="ev.event_type === 'pickup' ? 'warning' : 'success'" size="small">
            {{ ev.event_type === 'pickup' ? '拿取' : '放回' }}
          </el-tag>
          <span class="product-name">商品 ID：{{ ev.product_id }}</span>
          <span class="conf">置信度 {{ (ev.confidence * 100).toFixed(0) }}%</span>
          <span class="time">{{ ev.created_at }}</span>
        </div>
        <div class="event-actions" v-if="ev.event_status === 'pending'">
          <el-button size="small" type="success" @click="handle(ev.id, 'confirm')">确认</el-button>
          <el-button size="small" type="danger" plain @click="handle(ev.id, 'cancel')">不是我</el-button>
        </div>
        <el-tag v-else :type="ev.event_status === 'confirmed' ? 'success' : 'info'" size="small">
          {{ ev.event_status === 'confirmed' ? '已确认' : '已撤销' }}
        </el-tag>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getMySession, getEvents, confirmEvent } from '../api/index.js'
import { ElMessage } from 'element-plus'

const events = ref([])
const loading = ref(false)
const sessionId = ref(null)

onMounted(load)

async function load() {
  loading.value = true
  try {
    const s = await getMySession()
    if (s.data) {
      sessionId.value = s.data.id
      const res = await getEvents(s.data.id)
      events.value = res.data
    }
  } catch {} finally {
    loading.value = false
  }
}

async function handle(id, action) {
  try {
    await confirmEvent(id, action)
    ElMessage.success(action === 'confirm' ? '已确认' : '已撤销')
    load()
  } catch {}
}
</script>

<style scoped>
.event-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}
.event-card:last-child { border-bottom: none; }
.event-info { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.product-name { font-weight: bold; }
.conf { color: #999; font-size: 12px; }
.time { color: #bbb; font-size: 12px; }
.event-actions { display: flex; gap: 8px; }
</style>
