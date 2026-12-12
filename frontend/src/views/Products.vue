<template>
  <div>
    <!-- 训练配置 -->
    <el-card shadow="never" style="margin-bottom:16px">
      <template #header><span>商品模型训练配置</span></template>
      <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">
        <span style="color:#666">训练商品名：</span>
        <el-input v-model="trainName" placeholder="如 可乐" style="width:200px" />
        <el-button type="primary" @click="handleSaveTrainName">保存</el-button>
        <span style="color:#999;font-size:12px">
          保存后，双击「train-drink（商品训练）.bat」会自动用这个名字训练，无需改代码
        </span>
      </div>
      <div style="margin-top:10px;color:#666">
        已训练商品名：
        <el-tag v-if="trainedName" type="success">{{ trainedName }}</el-tag>
        <span v-else style="color:#999">暂无（还没训练过）</span>
      </div>
    </el-card>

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
        <el-table-column label="操作" width="90">
          <template #default="{ row }">
            <el-button size="small" type="danger" plain @click="handleDelete(row)">移除</el-button>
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
import { getProducts, createProduct, deleteProduct, getTrainName, setTrainName, getTrainedName } from '../api/index.js'
import { ElMessage, ElMessageBox } from 'element-plus'

const products = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const form = ref({ product_code: '', name: '', category: '', price: 0 })
const trainName = ref('')
const trainedName = ref('')

async function load() {
  loading.value = true
  try {
    const res = await getProducts()
    products.value = res.data
  } finally {
    loading.value = false
  }
}

async function loadTrainName() {
  try {
    const res = await getTrainName()
    trainName.value = res.data.name
  } catch {}
}

async function loadTrainedName() {
  try {
    const res = await getTrainedName()
    trainedName.value = res.data.name
  } catch {}
}

async function handleSaveTrainName() {
  if (!trainName.value.trim()) {
    ElMessage.warning('请输入训练商品名')
    return
  }
  try {
    await setTrainName(trainName.value.trim())
    ElMessage.success('训练商品名已保存')
  } catch (e) {
    ElMessage.error('保存失败：' + (e.response?.data?.error || e.message))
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

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确认移除商品「${row.name}」？`, '提示', { type: 'warning' })
  } catch {
    return  // 用户取消
  }
  try {
    await deleteProduct(row.id)
    ElMessage.success('已移除')
    load()
  } catch (e) {
    ElMessage.error('移除失败：' + (e.response?.data?.error || e.message))
  }
}

onMounted(() => {
  load()
  loadTrainName()
  loadTrainedName()
})
</script>
