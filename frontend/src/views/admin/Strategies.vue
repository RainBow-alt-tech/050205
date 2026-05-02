<template>
  <div class="strategies-page">
    <h2 class="page-title">攻略管理</h2>
    
    <el-card>
      <el-tabs v-model="activeTab" class="strategies-tabs">
        <el-tab-pane label="待审核" name="pending">
          <el-table :data="strategyList" v-loading="loading" stripe>
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
            <el-table-column prop="author_name" label="作者" width="100" />
            <el-table-column prop="destination_name" label="目的地" width="120" />
            <el-table-column prop="view_count" label="浏览量" width="100" />
            <el-table-column prop="created_at" label="创建时间" width="180">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="viewStrategy(row)">查看</el-button>
                <el-button type="success" link size="small" @click="handleApprove(row)">通过</el-button>
                <el-button type="danger" link size="small" @click="handleReject(row)">拒绝</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        
        <el-tab-pane label="已通过" name="approved">
          <el-table :data="approvedList" v-loading="loading" stripe>
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
            <el-table-column prop="author_name" label="作者" width="100" />
            <el-table-column prop="destination_name" label="目的地" width="120" />
            <el-table-column prop="view_count" label="浏览量" width="100" />
            <el-table-column prop="like_count" label="点赞数" width="100" />
            <el-table-column prop="created_at" label="创建时间" width="180">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="viewStrategy(row)">查看</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
      
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :page-sizes="[10, 20, 50]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next"
        @size-change="loadData"
        @current-change="loadData"
        class="pagination"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as adminApi from '@/api/admin'
import * as strategyApi from '@/api/strategy'
import dayjs from 'dayjs'

const router = useRouter()
const loading = ref(false)
const activeTab = ref('pending')
const strategyList = ref([])
const approvedList = ref([])

const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0
})

const formatDate = (date) => {
  if (!date) return ''
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

const loadPendingStrategies = async () => {
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize
    }
    const res = await adminApi.getPendingStrategies(params)
    strategyList.value = res.data?.items || []
    pagination.total = res.data?.total || 0
  } catch (error) {
    console.error('获取待审核攻略失败:', error)
  }
}

const loadApprovedStrategies = async () => {
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      status: 'approved'
    }
    const res = await strategyApi.getStrategies(params)
    approvedList.value = res.data?.items || []
    pagination.total = res.data?.total || 0
  } catch (error) {
    console.error('获取已通过攻略失败:', error)
  }
}

const loadData = async () => {
  loading.value = true
  try {
    if (activeTab.value === 'pending') {
      await loadPendingStrategies()
    } else {
      await loadApprovedStrategies()
    }
  } finally {
    loading.value = false
  }
}

const viewStrategy = (row) => {
  router.push(`/strategies/${row.id}`)
}

const handleApprove = async (row) => {
  try {
    await ElMessageBox.confirm('确定要通过该攻略吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'success'
    })
    await adminApi.approveStrategy(row.id)
    ElMessage.success('审核通过')
    loadData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('审核失败:', error)
      ElMessage.error('审核失败')
    }
  }
}

const handleReject = async (row) => {
  try {
    await ElMessageBox.confirm('确定要拒绝该攻略吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await adminApi.rejectStrategy(row.id)
    ElMessage.success('已拒绝')
    loadData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('操作失败:', error)
      ElMessage.error('操作失败')
    }
  }
}

watch(activeTab, () => {
  pagination.page = 1
  loadData()
})

onMounted(() => {
  loadData()
})
</script>

<style scoped lang="scss">
.strategies-page {
  .page-title {
    font-size: 20px;
    font-weight: 600;
    margin: 0 0 20px 0;
    color: #333;
  }
  
  .pagination {
    margin-top: 20px;
    justify-content: flex-end;
  }
}
</style>
