<template>
  <div>
    <!-- 当前画面里的顾客 -->
    <el-card shadow="never" style="margin-bottom:16px">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span>当前画面里的顾客（视觉全局号）</span>
          <el-button size="small" @click="loadAll">刷新</el-button>
        </div>
      </template>
      <el-row :gutter="12">
        <el-col :span="6" v-for="p in presence" :key="p.visual_global_id">
          <el-card shadow="hover" class="person-card" :class="{ 'is-bound': isBound(p.visual_global_id) }">
            <div class="gid">{{ p.visual_global_id }}</div>
            <div class="sub">{{ bindingName(p.visual_global_id) || '未绑定' }}</div>
          </el-card>
        </el-col>
        <el-col :span="24" v-if="!presence.length">
          <el-empty description="暂未检测到顾客（请确认视觉模块 multi_camera_reid.py 已运行）" />
        </el-col>
      </el-row>
    </el-card>

    <!-- 绑定操作 -->
    <el-card shadow="never" style="margin-bottom:16px">
      <template #header><span>绑定操作</span></template>
      <el-form inline>
        <el-form-item label="全局号">
          <el-select v-model="bindForm.visual_global_id" placeholder="选择全局号" style="width:180px">
            <el-option v-for="p in presence" :key="p.visual_global_id"
              :label="p.visual_global_id" :value="p.visual_global_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="绑定到会话">
          <el-select v-model="bindForm.session_id" placeholder="选择会话" style="width:240px">
            <el-option v-for="s in sessions" :key="s.id"
              :label="`会话#${s.id} — ${s.username || s.global_user_id}`" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleBind">绑 定</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 当前活跃绑定 -->
    <el-card shadow="never">
      <template #header><span>当前活跃绑定</span></template>
      <el-table :data="bindings" stripe v-loading="loading">
        <el-table-column prop="visual_global_id" label="全局号" width="160" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'">
              {{ row.status === 'active' ? '生效中' : '已失效' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="session_id" label="会话 ID" width="100" />
        <el-table-column prop="user_id" label="用户 ID" width="100" />
        <el-table-column prop="bound_at" label="绑定时间" />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button size="small" type="danger" plain
              :disabled="row.status !== 'active'"
              @click="handleUnbind(row)">解绑</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import {
  listIdentityPresence,
  listBindings,
  listActiveSessions,
  bindIdentity,
  unbindIdentity,
} from '../api/index.js'
import { ElMessage } from 'element-plus'

const presence = ref([])
const bindings = ref([])
const sessions = ref([])
const loading = ref(false)
const bindForm = ref({ visual_global_id: '', session_id: null })
let timer = null

function isBound(gid) {
  return bindings.value.some(b => b.visual_global_id === gid && b.status === 'active')
}

function bindingName(gid) {
  const b = bindings.value.find(x => x.visual_global_id === gid && x.status === 'active')
  if (!b) return null
  const s = sessions.value.find(x => x.id === b.session_id)
  return s ? `${s.username || ''}（会话#${s.id}）` : `会话#${b.session_id}`
}

async function loadPresence() {
  try {
    const res = await listIdentityPresence()
    presence.value = res.data
  } catch {}
}

async function loadBindings() {
  try {
    const res = await listBindings()
    bindings.value = res.data
  } catch {}
}

async function loadSessions() {
  try {
    const res = await listActiveSessions()
    sessions.value = res.data
  } catch {}
}

async function loadAll() {
  loading.value = true
  await Promise.all([loadPresence(), loadBindings(), loadSessions()])
  loading.value = false
}

async function handleBind() {
  if (!bindForm.value.visual_global_id || !bindForm.value.session_id) {
    ElMessage.warning('请选择全局号和会话')
    return
  }
  try {
    await bindIdentity(bindForm.value.session_id, bindForm.value.visual_global_id)
    ElMessage.success('绑定成功')
    bindForm.value = { visual_global_id: '', session_id: null }
    loadAll()
  } catch (err) {
    ElMessage.error(err.response?.data?.error || '绑定失败')
  }
}

async function handleUnbind(row) {
  try {
    await unbindIdentity(row.session_id)
    ElMessage.success('已解绑')
    loadAll()
  } catch (err) {
    ElMessage.error(err.response?.data?.error || '解绑失败')
  }
}

onMounted(() => {
  loadAll()
  // 每 3 秒轮询刷新画面里的身份
  timer = setInterval(loadPresence, 3000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.person-card { text-align: center; }
.person-card .gid { font-weight: bold; font-size: 16px; }
.person-card .sub { font-size: 12px; color: #999; margin-top: 4px; }
.person-card.is-bound { border-color: #67c23a; background: #f0f9eb; }
</style>
