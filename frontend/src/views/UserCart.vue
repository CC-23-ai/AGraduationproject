<template>
  <div>
    <el-card shadow="never">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span>我的购物清单</span>
          <el-button type="primary" :disabled="!cart.items?.length" @click="handleCheckout">
            确认结算
          </el-button>
        </div>
      </template>

      <el-empty v-if="!cart.items?.length" description="购物车为空" />

      <el-table v-else :data="cart.items" stripe v-loading="loading">
        <el-table-column prop="product_name" label="商品" />
        <el-table-column prop="unit_price" label="单价" width="100">
          <template #default="{ row }">¥ {{ row.unit_price.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="quantity" label="数量" width="80" />
        <el-table-column prop="subtotal" label="小计" width="100">
          <template #default="{ row }">¥ {{ row.subtotal.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button size="small" type="danger" plain @click="handleRemove(row.id)">移除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div v-if="cart.items?.length"
        style="text-align:right;margin-top:16px;font-size:18px;font-weight:bold;color:#409EFF">
        合计：¥ {{ (cart.total || 0).toFixed(2) }}
      </div>
    </el-card>

    <!-- 结算结果 -->
    <el-card shadow="never" style="margin-top:16px" v-if="order">
      <template #header>
        <el-icon style="color:#67C23A"><CircleCheck /></el-icon>
        订单已生成
      </template>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="订单号">{{ order.order_no }}</el-descriptions-item>
        <el-descriptions-item label="总金额">¥ {{ order.total_amount?.toFixed(2) }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag type="warning">待支付</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ order.created_at }}</el-descriptions-item>
      </el-descriptions>
      <div style="margin-top:16px;text-align:right">
        <el-button type="primary" @click="$router.push('/my/orders')">查看我的订单</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { CircleCheck } from '@element-plus/icons-vue'
import { getMySession, removeCartItem, createOrder } from '../api/index.js'
import { ElMessage } from 'element-plus'

const cart = ref({})
const loading = ref(false)
const order = ref(null)
const sessionId = ref(null)

onMounted(load)

async function load() {
  loading.value = true
  try {
    const res = await getMySession()
    if (res.data) {
      sessionId.value = res.data.id
      cart.value = { items: res.data.items, total: res.data.total }
    }
  } catch {} finally {
    loading.value = false
  }
}

async function handleRemove(itemId) {
  await removeCartItem(itemId)
  load()
}

async function handleCheckout() {
  if (!sessionId.value) return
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
