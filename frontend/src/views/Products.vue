<template>
  <div>
    <el-card shadow="never">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span>商品管理</span>
          <el-button type="primary" @click="dialogVisible = true">新增商品</el-button>
        </div>
      </template>

      <el-table :data="products" stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="product_code" label="编码" width="120" />
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="category" label="分类" width="100" />
        <el-table-column prop="price" label="单价（元）" width="110">
          <template #default="{ row }">{{ row.price.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? '上架' : '下架' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增商品弹窗 -->
    <el-dialog v-model="dialogVisible" title="新增商品" width="420px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="商品编码">
          <el-input v-model="form.product_code" placeholder="如 COKE001" />
        </el-form-item>
        <el-form-item label="商品名称">
          <el-input v-model="form.name" placeholder="如 可乐" />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="form.category" placeholder="如 饮料" />
        </el-form-item>
        <el-form-item label="单价（元）">
          <el-input-number v-model="form.price" :min="0" :precision="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getProducts, createProduct } from '../api/index.js'
import { ElMessage } from 'element-plus'

const products = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const form = ref({ product_code: '', name: '', category: '', price: 0 })

async function load() {
  loading.value = true
  try {
    const res = await getProducts()
    products.value = res.data
  } finally {
    loading.value = false
  }
}

async function handleCreate() {
  try {
    await createProduct(form.value)
    ElMessage.success('商品已添加')
    dialogVisible.value = false
    form.value = { product_code: '', name: '', category: '', price: 0 }
    load()
  } catch (e) {
    ElMessage.error('添加失败：' + (e.response?.data?.error || e.message))
  }
}

onMounted(load)
</script>
