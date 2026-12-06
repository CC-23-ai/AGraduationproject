<template>
  <div>
    <el-card shadow="never">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span>购物清单</span>
          <div>
            <el-input v-model="sessionId" placeholder="会话 ID" style="width:120px;margin-right:8px" />
            <el-button @click="load">查询</el-button>
            <el-button type="primary" style="margin-left:8px" @click="handleCheckout" :disabled="!cart.items?.length">结算</el-button>
          </div>
        </div>
      </template>

      <el-table :data="cart.items || []" stripe v-loading="loading">
        <el-table-column prop="product_name" label="商品名称" />
        <el-table-column prop="unit_price" label="单价（元）" width="110">
          <template #default="{ row }">{{ row.unit_price.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="quantity" label="数量" width="80" />
        <el-table-column prop="subtotal" label="小计（元）" width="110">
          <template #default="{ row }">{{ row.subtotal.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button size="small" type="danger" @click="handleRemove(row.id)">移除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div style="text-align:right;margin-top:16px;font-size:16px;font-weight:bold">
        合计：¥ {{ (cart.total || 0).toFixed(2) }}
      </div>
    </el-card>

    <!-- 订单结果 -->
    <el-card shadow="never" style="margin-top:16px" v-if="order">
      <template #header>订单已生成</template>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="订单号">{{ order.order_no }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ order.order_status }}</el-descriptions-item>
        <el-descriptions-item label="总金额">¥ {{ order.total_amount?.toFixed(2) }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ order.created_at }}</el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { getSessionCart, removeCartItem, createOrder } from '../api/index.js'
import { ElMessage } from 'element-plus'

const sessionId = ref(1)
const cart = ref({})
const loading = ref(false)
const order = ref(null)

async function load() {
  loading.value = true
  try {
    const res = await getSessionCart(sessionId.value)
    cart.value = res.data
  } catch {
    ElMessage.error('会话不存在或购物车为空')
    cart.value = {}
  } finally {
    loading.value = false
  }
}

async function handleRemove(itemId) {
  await removeCartItem(itemId)
  load()
}

async function handleCheckout() {
  try {
    const res = await createOrder({ session_id: sessionId.value })
    order.value = res.data
    ElMessage.success('订单已生成')
    load()
  } catch (e) {
    ElMessage.error('结算失败：' + (e.response?.data?.error || e.message))
  }
}
</script>
