<template>
  <div class="login-bg">
    <el-card class="login-card" shadow="always">
      <div class="login-logo">🛒</div>
      <div class="login-title">注册账号</div>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-position="top"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="form.username"
            placeholder="请输入用户名"
            clearable
            :prefix-icon="UserIcon"
          />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="至少 6 位"
            show-password
            :prefix-icon="LockIcon"
          />
        </el-form-item>

        <el-form-item label="确认密码" prop="confirm">
          <el-input
            v-model="form.confirm"
            type="password"
            placeholder="再次输入密码"
            show-password
            :prefix-icon="LockIcon"
            @keyup.enter="handleSignup"
          />
        </el-form-item>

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
          style="width:100%;margin-bottom:12px"
          :loading="loading"
          @click="handleSignup"
        >
          注 册
        </el-button>

        <div style="text-align:center;color:#999;font-size:13px">
          已有账号？
          <el-link type="primary" @click="$router.push('/login')">立即登录</el-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { User as UserIcon, Lock as LockIcon } from '@element-plus/icons-vue'
import { signup } from '../api/index.js'
import { checkPasswordFun } from '../utils/checkPassword.js'
import { ElMessage } from 'element-plus'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const errorMsg = ref('')
const form = ref({ username: '', password: '', confirm: '' })

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (!value) return callback()
        const result = checkPasswordFun(value, form.value.username || 'placeholder')
        if (!result.flag) callback(new Error(result.message))
        else callback()
      },
      trigger: 'blur',
    },
  ],
  confirm: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== form.value.password) callback(new Error('两次密码不一致'))
        else callback()
      },
      trigger: 'blur',
    },
  ],
}

async function handleSignup() {
  // 先用 checkPasswordFun 整体校验
  const check = checkPasswordFun(form.value.password, form.value.username)
  if (!check.flag) {
    errorMsg.value = check.message
    return
  }

  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  errorMsg.value = ''
  try {
    await signup({ username: form.value.username, password: form.value.password })
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (err) {
    errorMsg.value = err.response?.data?.error || '注册失败，请稍后重试'
  } finally {
    loading.value = false
  }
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
</style>
