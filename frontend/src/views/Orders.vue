<template>
  <div>
    <el-card shadow="never">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span>订单管理</span>
          <div>
            <el-input v-model="orderNo" placeholder="输入订单号" style="width:220px;margin-right:8px" />
            <el-button @click="load">查询</el-button>
          </div>
        </div>
      </template>

      <div v-if="order">
        <el-descriptions :column="2" border style="margin-bottom:16px">
          <el-descriptions-item label="订单号">{{ order.order_no }}</el-descriptions-item>
          <el-descriptions-item label="会话 ID">{{ order.session_id }}</el-descriptions-item>
          <el-descriptions-item label="总金额">¥ {{ order.total_amount?.toFixed(2) }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="{pending:'warning', paid:'success', failed:'danger', closed:'info'}[order.order_status] || ''">
              {{ { pending:'待支付', paying:'支付中', paid:'已支付', failed:'支付失败', closed:'已关闭' }[order.order_status] || order.order_status }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间" :span="2">{{ order.created_at }}</el-descriptions-item>
        </el-descriptions>

        <el-table :data="order.items || []" stripe>
          <el-table-column prop="product_name" label="商品" />
          <el-table-column prop="unit_price" label="单价" width="100">
            <template #default="{ row }">¥ {{ row.unit_price?.toFixed(2) }}</template>
          </el-table-column>
          <el-table-column prop="quantity" label="数量" width="80" />
          <el-table-column prop="subtotal" label="小计" width="100">
            <template #default="{ row }">¥ {{ row.subtotal?.toFixed(2) }}</template>
          </el-table-column>
        </el-table>
      </div>
      <el-empty v-else description="请输入订单号查询" />
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { getOrder } from '../api/index.js'
import { ElMessage } from 'element-plus'

const orderNo = ref('')
const order = ref(null)

async function load() {
  if (!orderNo.value.trim()) return
  try {
    const res = await getOrder(orderNo.value.trim())
    order.value = res.data
  } catch {
    ElMessage.error('订单不存在')
    order.value = null
  }
}
</script>
