<template>
  <el-card class="my-strategies-card">
    <template #header>
      <div class="card-header">
        <span class="card-title">我的攻略</span>
        <el-button type="primary" @click="$router.push('/strategy/create')">
          <el-icon><Plus /></el-icon>
          发布新攻略
        </el-button>
      </div>
    </template>
    
    <div class="strategies-list" v-loading="loading">
      <el-table
        :data="strategies"
        v-if="strategies.length > 0"
        style="width: 100%"
      >
        <el-table-column prop="title" label="标题" min-width="200">
          <template #default="{ row }">
            <div class="title-cell">
              <div class="title-cover" v-if="row.cover_image">
                <img :src="row.cover_image" />
              </div>
              <div class="title-content">
                <span class="title-text">{{ row.title }}</span>
                <div class="title-meta">
                  <span>{{ formatDate(row.created_at) }}</span>
                  <el-tag :type="getStatusType(row.status)" size="small">
                    {{ getStatusText(row.status) }}
                  </el-tag>
                </div>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="view_count" label="浏览" width="100" align="center" />
        <el-table-column prop="like_count" label="点赞" width="80" align="center" />
        <el-table-column prop="comment_count" label="评论" width="80" align="center" />
        <el-table-column label="操作" width="180" align="center" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" link @click="viewStrategy(row)">
              查看
            </el-button>
            <el-button type="primary" size="small" link @click="editStrategy(row)">
              编辑
            </el-button>
            <el-button type="danger" size="small" link @click="deleteStrategy(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-empty v-else description="暂无攻略，快来发布第一篇吧" />
    </div>
    
    <el-pagination
      v-if="!loading && total > 0"
      v-model:current-page="currentPage"
      v-model:page-size="pageSize"
      :page-sizes="[10, 20, 50]"
      :total="total"
      layout="total, sizes, prev, pager, next"
      @size-change="fetchStrategies"
      @current-change="fetchStrategies"
      class="pagination"
    />
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getMyStrategies, deleteStrategy } from '@/api/strategy'
import dayjs from 'dayjs'

const router = useRouter()

const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const strategies = ref([])

function formatDate(date) {
  if (!date) return ''
  return dayjs(date).format('YYYY-MM-DD')
}

function getStatusType(status) {
  const map = {
    'draft': 'info',
    'published': 'success',
    'rejected': 'danger'
  }
  return map[status] || 'info'
}

function getStatusText(status) {
  const map = {
    'draft': '草稿',
    'published': '已发布',
    'rejected': '已拒绝'
  }
  return map[status] || '草稿'
}

function viewStrategy(row) {
  router.push(`/strategies/${row.id}`)
}

function editStrategy(row) {
  router.push(`/strategy/edit/${row.id}`)
}

async function deleteStrategy(row) {
  try {
    await ElMessageBox.confirm('确定要删除这篇攻略吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await deleteStrategy(row.id)
    ElMessage.success('删除成功')
    fetchStrategies()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}

async function fetchStrategies() {
  loading.value = true
  try {
    const response = await getMyStrategies({
      page: currentPage.value,
      page_size: pageSize.value
    })
    strategies.value = response.data?.items || []
    total.value = response.data?.total || 0
  } catch (error) {
    console.error('获取攻略列表失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchStrategies()
})
</script>

<style scoped lang="scss">
.my-strategies-card {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .card-title {
      font-size: 18px;
      font-weight: 600;
      color: #303133;
    }
  }
  
  .strategies-list {
    .title-cell {
      display: flex;
      gap: 12px;
      
      .title-cover {
        width: 60px;
        height: 45px;
        border-radius: 4px;
        overflow: hidden;
        flex-shrink: 0;
        
        img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
      }
      
      .title-content {
        display: flex;
        flex-direction: column;
        justify-content: center;
        min-width: 0;
        
        .title-text {
          color: #303133;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
          
          &:hover {
            color: #409eff;
            cursor: pointer;
          }
        }
        
        .title-meta {
          display: flex;
          align-items: center;
          gap: 10px;
          margin-top: 4px;
          font-size: 12px;
          color: #909399;
        }
      }
    }
  }
  
  .pagination {
    margin-top: 20px;
    justify-content: flex-end;
  }
}
</style>
