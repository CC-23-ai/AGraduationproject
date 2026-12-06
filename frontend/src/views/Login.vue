<template>
  <div class="login-bg">
    <el-card class="login-card" shadow="always">
      <div class="login-logo">🛒</div>
      <div class="login-title">无人超市智能结算系统</div>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-position="top"
        @submit.prevent="handleLogin"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="form.username"
            placeholder="请输入用户名"
            clearable
            :prefix-icon="UserIcon"
            @keyup.enter="handleLogin"
          />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            show-password
            :prefix-icon="LockIcon"
            @keyup.enter="handleLogin"
          />
        </el-form-item>

        <div style="display:flex;justify-content:space-between;margin-bottom:16px">
          <el-checkbox v-model="rememberMe">记住用户名</el-checkbox>
          <span class="fail-hint" v-if="failCount > 0">
            登录失败 {{ failCount }} 次
          </span>
        </div>

        <!-- 错误提示 -->
        <el-alert
          v-if="errorMsg"
          :title="errorMsg"
          type="error"
          show-icon
          :closable="false"
          style="margin-bottom:12px"
        />

        <el-button
          type="primary"
          style="width:100%"
          :loading="loading"
          :disabled="locked"
          @click="handleLogin"
        >
          {{ locked ? `请等待 ${lockCountdown} 秒` : '登 录' }}
        </el-button>

        <div style="text-align:center;color:#999;font-size:13px;margin-top:14px">
          还没有账号？
          <el-link type="primary" @click="$router.push('/signup')">立即注册</el-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { User as UserIcon, Lock as LockIcon } from '@element-plus/icons-vue'
import { login } from '../api/index.js'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const errorMsg = ref('')
const failCount = ref(0)
const locked = ref(false)
const lockCountdown = ref(0)
const rememberMe = ref(false)
let lockTimer = null

const form = ref({ username: '', password: '' })

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

onMounted(() => {
  const saved = localStorage.getItem('remembered_username')
  if (saved) {
    form.value.username = saved
    rememberMe.value = true
  }
})

onUnmounted(() => {
  if (lockTimer) clearInterval(lockTimer)
})

async function handleLogin() {
  if (locked.value) return

  // 表单验证
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  errorMsg.value = ''

  try {
    const res = await login(form.value)

    // 记住用户名
    if (rememberMe.value) {
      localStorage.setItem('remembered_username', form.value.username)
    } else {
      localStorage.removeItem('remembered_username')
    }

    localStorage.setItem('token', res.data.access_token)
    localStorage.setItem('user', JSON.stringify(res.data.user))

    failCount.value = 0
    router.push('/')

  } catch (err) {
    failCount.value++
    const status = err.response?.status
    const msg = err.response?.data?.error

    if (status === 401) {
      errorMsg.value = '用户名或密码错误，请重新输入'
      form.value.password = ''
    } else if (status === 0 || !err.response) {
      errorMsg.value = '无法连接服务器，请检查网络'
    } else {
      errorMsg.value = msg || '登录失败，请稍后重试'
    }

    // 连续失败 5 次锁定 30 秒
    if (failCount.value >= 5) {
      startLock(30)
    }
  } finally {
    loading.value = false
  }
}

function startLock(seconds) {
  locked.value = true
  lockCountdown.value = seconds
  lockTimer = setInterval(() => {
    lockCountdown.value--
    if (lockCountdown.value <= 0) {
      clearInterval(lockTimer)
      locked.value = false
      failCount.value = 0
      errorMsg.value = ''
    }
  }, 1000)
}
</script>

<style scoped>
.login-bg {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 60%, #0f3460 100%);
}
.login-card { width: 380px; padding: 16px 24px 24px; border-radius: 12px; }
.login-logo { text-align: center; font-size: 36px; margin-bottom: 8px; }
.login-title {
  text-align: center;
  font-size: 17px;
  font-weight: bold;
  margin-bottom: 24px;
  color: #303133;
}
.fail-hint { font-size: 12px; color: #F56C6C; }
</style>
