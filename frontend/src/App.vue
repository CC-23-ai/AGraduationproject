<template>
  <el-container class="layout">
    <el-aside width="200px" class="aside">
      <div class="logo">无人超市系统</div>
      <el-menu :router="true" :default-active="$route.path" background-color="#1a1a2e" text-color="#ccc" active-text-color="#409EFF">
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
      </el-menu>
    </el-aside>
    <el-main class="main">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { HomeFilled, Goods, VideoCamera, ShoppingCart, List } from '@element-plus/icons-vue'
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif; background: #f5f7fa; }
.layout { height: 100vh; }
.aside { background: #1a1a2e; }
.logo { color: #fff; font-size: 15px; font-weight: bold; padding: 20px 16px; border-bottom: 1px solid #2a2a4e; }
.main { padding: 24px; overflow-y: auto; }
</style>
