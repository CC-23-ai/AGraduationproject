<template>
  <div>
    <el-row :gutter="16" style="margin-bottom:24px">
      <el-col :span="6">
        <el-card shadow="never">
          <div class="stat-label">商品种类</div>
          <div class="stat-value">{{ products.length }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="never">
          <div class="stat-label">待确认事件</div>
          <div class="stat-value warning">{{ pendingCount }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="never">
          <div class="stat-label">今日订单</div>
          <div class="stat-value">{{ orders.length }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="never">
          <div class="stat-label">后端状态</div>
          <div class="stat-value" :class="online ? 'ok' : 'err'">{{ online ? '在线' : '离线' }}</div>
        </el-card>
      </el-col>
    </el-row>
    <el-card shadow="never">
      <template #header>系统说明</template>
      <p style="color:#666;line-height:2">
        本系统通过摄像头采集视频，使用目标检测与多目标跟踪识别顾客与商品，
        结合货架区域分析商品拿取与放回行为，自动更新购物清单并支持订单结算。
      </p>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getProducts } from '../api/index.js'
import axios from 'axios'

const products = ref([])
const orders = ref([])
const pendingCount = ref(0)
const online = ref(false)

onMounted(async () => {
  try {
    const res = await getProducts()
    products.value = res.data
    online.value = true
  } catch {
    online.value = false
  }
})
</script>

<style scoped>
.stat-label { font-size: 13px; color: #999; margin-bottom: 8px; }
.stat-value { font-size: 28px; font-weight: bold; color: #303133; }
.stat-value.warning { color: #E6A23C; }
.stat-value.ok { color: #67C23A; }
.stat-value.err { color: #F56C6C; }
</style>
