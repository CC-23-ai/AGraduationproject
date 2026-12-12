<template>
  <div>
    <el-card shadow="never">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span>摄像头状态</span>
          <el-button size="small" @click="load">刷新</el-button>
        </div>
      </template>

      <!-- 统计 -->
      <el-row :gutter="16" style="margin-bottom:20px">
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-num">{{ cameras.length }}</div>
            <div class="stat-label">摄像头总数</div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-num" style="color:#67c23a">{{ openCount }}</div>
            <div class="stat-label">已打开</div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-num" style="color:#f56c6c">{{ failedCount }}</div>
            <div class="stat-label">打开失败</div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 列表 -->
      <el-table :data="cameras" stripe v-loading="loading">
        <el-table-column prop="camera_id" label="摄像头编号" width="160">
          <template #default="{ row }">
            <b>摄像头 {{ row.camera_id }}</b>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="140">
          <template #default="{ row }">
            <el-tag :type="row.status === 'open' ? 'success' : 'danger'">
              {{ row.status === 'open' ? '已打开' : '打开失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="last_seen" label="最后上报时间" />
      </el-table>

      <el-empty v-if="!cameras.length && !loading"
        description="暂无摄像头状态（请确认视觉模块 multi_camera_reid.py 已运行）" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { listCameras } from '../api/index.js'

const cameras = ref([])
const loading = ref(false)
let timer = null

const openCount = computed(() => cameras.value.filter(c => c.status === 'open').length)
const failedCount = computed(() => cameras.value.filter(c => c.status === 'failed').length)

async function load() {
  loading.value = true
  try {
    const res = await listCameras()
    cameras.value = res.data
  } catch {
    cameras.value = []
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  load()
  timer = setInterval(load, 3000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.stat-card { text-align: center; }
.stat-num { font-size: 28px; font-weight: bold; }
.stat-label { font-size: 13px; color: #999; margin-top: 4px; }
</style>
