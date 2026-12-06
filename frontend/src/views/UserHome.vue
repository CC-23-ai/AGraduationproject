<template>
  <div>
    <!-- 顶部欢迎 + 开始购物 -->
    <el-card shadow="never" style="margin-bottom:16px">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <div>
          <div style="font-size:18px;font-weight:bold">你好，{{ username }} 👋</div>
          <div style="color:#999;margin-top:4px;font-size:13px">
            {{ session ? '购物进行中' : '暂无进行中的购物会话' }}
          </div>
        </div>
        <el-button type="primary" @click="handleStart" :loading="starting" v-if="!session">
          开始购物
        </el-button>
        <el-tag type="success" v-else>会话 #{{ session.id }}</el-tag>
      </div>
    </el-card>

    <!-- 购物车概览 -->
    <el-row :gutter="16" v-if="session">
      <el-col :span="8">
        <el-card shadow="never">
          <div class="stat-label">购物车商品</div>
          <div class="stat-value">{{ session.items?.length ?? 0 }} 件</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="never">
          <div class="stat-label">待确认事件</div>
          <div class="stat-value warning">{{ pendingCount }}</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="never">
          <div class="stat-label">合计金额</div>
          <div class="stat-value">¥ {{ (session.total ?? 0).toFixed(2) }}</div>
        </el-card>
      </el-col>
    </el-row>

    <div style="display:flex;gap:12px;margin-top:16px" v-if="session">
      <el-button type="primary" @click="$router.push('/my/cart')" style="flex:1">查看购物清单</el-button>
      <el-button @click="$router.push('/my/events')" style="flex:1">待确认事件</el-button>
      <el-button @click="$router.push('/my/orders')" style="flex:1">我的订单</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getMySession, createSession, getEvents } from '../api/index.js'
import { ElMessage } from 'element-plus'

const session = ref(null)
const starting = ref(false)
const pendingCount = ref(0)
const username = computed(() => {
  try { return JSON.parse(localStorage.getItem('user') || '{}').username || '用户' } catch { return '用户' }
})

onMounted(async () => {
  try {
    const res = await getMySession()
    if (res.data) {
      session.value = res.data
      const ev = await getEvents(res.data.id)
      pendingCount.value = ev.data.filter(e => e.event_status === 'pending').length
    }
  } catch {}
})

async function handleStart() {
  starting.value = true
  try {
    const res = await createSession()
    session.value = { ...res.data, items: [], total: 0 }
    ElMessage.success('购物会话已开始')
  } catch {} finally {
    starting.value = false
  }
}
</script>

<style scoped>
.stat-label { font-size: 13px; color: #999; margin-bottom: 8px; }
.stat-value { font-size: 26px; font-weight: bold; color: #303133; }
.stat-value.warning { color: #E6A23C; }
</style>
