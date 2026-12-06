<template>
  <div>
    <el-card shadow="never">
      <template #header>我的订单</template>

      <el-empty v-if="!orders.length" description="暂无订单记录" />

      <el-collapse v-else>
        <el-collapse-item v-for="order in orders" :key="order.id"
          :name="order.id">
          <template #title>
            <div style="display:flex;align-items:center;gap:12px;width:100%">
              <span style="font-weight:bold;font-size:13px">{{ order.order_no }}</span>
              <el-tag :type="statusType(order.order_status)" size="small">
                {{ statusLabel(order.order_status) }}
              </el-tag>
              <span style="margin-left:auto;color:#409EFF;font-weight:bold">
                ¥ {{ order.total_amount?.toFixed(2) }}
              </span>
              <span style="color:#bbb;font-size:12px;margin-right:12px">
                {{ order.created_at }}
              </span>
            </div>
          </template>

          <el-table :data="order.items || []" stripe size="small">
            <el-table-column prop="product_name" label="商品" />
            <el-table-column prop="unit_price" label="单价" width="90">
              <template #default="{ row }">¥ {{ row.unit_price?.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="quantity" label="数量" width="70" />
            <el-table-column prop="subtotal" label="小计" width="90">
              <template #default="{ row }">¥ {{ row.subtotal?.toFixed(2) }}</template>
            </el-table-column>
          </el-table>
        </el-collapse-item>
      </el-collapse>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getMyOrders } from '../api/index.js'

const orders = ref([])

onMounted(async () => {
  try {
    const res = await getMyOrders()
    orders.value = res.data
  } catch {}
})

function statusLabel(s) {
  return { pending: '待支付', paying: '支付中', paid: '已支付', failed: '支付失败', closed: '已关闭' }[s] || s
}
function statusType(s) {
  return { pending: 'warning', paid: 'success', failed: 'danger', closed: 'info' }[s] || ''
}
</script>
