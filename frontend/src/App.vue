<template>
  <!-- 未登录时只显示登录页 -->
  <router-view v-if="$route.meta.public" />

  <!-- 已登录显示侧边栏布局 -->
  <el-container v-else class="layout">
    <el-aside width="200px" class="aside">
      <div class="logo">无人超市系统</div>
      <el-menu :router="true" :default-active="$route.path"
        background-color="#1a1a2e" text-color="#ccc" active-text-color="#409EFF">
        <!-- 用户端菜单 -->
        <template v-if="!isAdmin">
          <el-menu-item index="/my">
            <el-icon><HomeFilled /></el-icon>我的购物
          </el-menu-item>
          <el-menu-item index="/my/cart">
            <el-icon><ShoppingCart /></el-icon>购物清单
          </el-menu-item>
          <el-menu-item index="/my/events">
            <el-icon><VideoCamera /></el-icon>待确认事件
          </el-menu-item>
          <el-menu-item index="/my/orders">
            <el-icon><List /></el-icon>我的订单
          </el-menu-item>
          <el-menu-item index="/change-password">
            <el-icon><Lock /></el-icon>修改密码
          </el-menu-item>
        </template>

        <!-- 管理端菜单 -->
        <template v-else>
          <el-menu-item index="/">
            <el-icon><HomeFilled /></el-icon>总览
          </el-menu-item>
          <el-menu-item index="/products">
            <el-icon><Goods /></el-icon>商品管理
          </el-menu-item>
          <el-menu-item index="/events">
            <el-icon><VideoCamera /></el-icon>行为事件
          </el-menu-item>
          <el-menu-item index="/cart">
            <el-icon><ShoppingCart /></el-icon>购物清单
          </el-menu-item>
          <el-menu-item index="/orders">
            <el-icon><List /></el-icon>订单管理
          </el-menu-item>
          <el-menu-item index="/users">
            <el-icon><User /></el-icon>用户管理
          </el-menu-item>
          <el-menu-item index="/bindings">
            <el-icon><Connection /></el-icon>身份绑定
          </el-menu-item>
          <el-menu-item index="/cameras">
            <el-icon><Monitor /></el-icon>摄像头状态
          </el-menu-item>
          <el-menu-item index="/change-password">
            <el-icon><Lock /></el-icon>修改密码
          </el-menu-item>
        </template>
      </el-menu>

      <!-- 底部：当前用户 + 退出 -->
      <div class="user-bar">
        <el-tag :type="isAdmin ? 'danger' : 'info'" size="small" style="margin-bottom:8px">
          {{ isAdmin ? '管理员' : '用户' }}
        </el-tag>
        <div class="username">{{ currentUser?.username }}</div>
        <el-button size="small" type="danger" plain style="width:100%;margin-top:8px"
          @click="handleLogout">退出登录</el-button>
      </div>
    </el-aside>

    <el-main class="main">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { HomeFilled, Goods, VideoCamera, ShoppingCart, List, User, Lock, Connection, Monitor } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()

// 依赖 route.path：登录/退出会触发路由变化，从而重新读取 localStorage，避免缓存旧角色
const currentUser = computed(() => {
  route.path
  try { return JSON.parse(localStorage.getItem('user') || 'null') } catch { return null }
})

const isAdmin = computed(() => currentUser.value?.role === 'admin')

function handleLogout() {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  router.push('/login')
}
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif; background: #f5f7fa; }
.layout { height: 100vh; }
.aside { background: #1a1a2e; display: flex; flex-direction: column; }
.logo { color: #fff; font-size: 15px; font-weight: bold; padding: 20px 16px; border-bottom: 1px solid #2a2a4e; }
.main { padding: 24px; overflow-y: auto; }
.user-bar {
  margin-top: auto;
  padding: 16px;
  border-top: 1px solid #2a2a4e;
}
.username { color: #ccc; font-size: 13px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
</style>
