<template>
  <div class="dashboard-page">
    <h2 class="page-title">数据统计</h2>
    
    <el-row :gutter="20" class="stats-cards">
      <el-col :span="6">
        <el-card class="stat-card users-card">
          <div class="stat-content">
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_users || 0 }}</div>
              <div class="stat-label">总用户数</div>
            </div>
            <el-icon :size="48" class="stat-icon"><UserFilled /></el-icon>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card strategies-card">
          <div class="stat-content">
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_strategies || 0 }}</div>
              <div class="stat-label">总攻略数</div>
            </div>
            <el-icon :size="48" class="stat-icon"><Document /></el-icon>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card pending-card">
          <div class="stat-content">
            <div class="stat-info">
              <div class="stat-value">{{ stats.pending_strategies || 0 }}</div>
              <div class="stat-label">待审核攻略</div>
            </div>
            <el-icon :size="48" class="stat-icon"><Timer /></el-icon>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card comments-card">
          <div class="stat-content">
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_comments || 0 }}</div>
              <div class="stat-label">总评论数</div>
            </div>
            <el-icon :size="48" class="stat-icon"><ChatDotRound /></el-icon>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" class="dashboard-content">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>待审核攻略</span>
            <el-button text type="primary" @click="goToPendingStrategies">查看全部</el-button>
          </template>
          <el-table :data="pendingStrategies" v-loading="loading" size="small">
            <el-table-column prop="title" label="标题" show-overflow-tooltip />
            <el-table-column prop="author_name" label="作者" width="100" />
            <el-table-column prop="created_at" label="创建时间" width="160">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button text type="primary" size="small" @click="viewStrategy(row)">查看</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>最新用户</span>
            <el-button text type="primary" @click="goToUsers">查看全部</el-button>
          </template>
          <el-table :data="recentUsers" v-loading="loading" size="small">
            <el-table-column prop="username" label="用户名" width="120" />
            <el-table-column prop="email" label="邮箱" show-overflow-tooltip />
            <el-table-column prop="created_at" label="注册时间" width="160">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import * as adminApi from '@/api/admin'
import * as userApi from '@/api/user'
import dayjs from 'dayjs'
import { UserFilled, Document, Timer, ChatDotRound } from '@element-plus/icons-vue'

const router = useRouter()
const loading = ref(false)
const stats = ref({})
const pendingStrategies = ref([])
const recentUsers = ref([])

const formatDate = (date) => {
  if (!date) return ''
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

const loadStats = async () => {
  try {
    const res = await adminApi.getDashboardStats()
    stats.value = res.data || {}
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

const loadPendingStrategies = async () => {
  try {
    const res = await adminApi.getPendingStrategies({ limit: 5 })
    pendingStrategies.value = res.data?.items || []
  } catch (error) {
    console.error('获取待审核攻略失败:', error)
  }
}

const loadRecentUsers = async () => {
  try {
    const res = await adminApi.getUsers({ limit: 5 })
    recentUsers.value = res.data?.items || []
  } catch (error) {
    console.error('获取最新用户失败:', error)
  }
}

const loadData = async () => {
  loading.value = true
  try {
    await Promise.all([loadStats(), loadPendingStrategies(), loadRecentUsers()])
  } finally {
    loading.value = false
  }
}

const goToPendingStrategies = () => {
  router.push('/admin/strategies')
}

const goToUsers = () => {
  router.push('/admin/users')
}

const viewStrategy = (row) => {
  router.push(`/strategies/${row.id}`)
}

onMounted(() => {
  loadData()
})
</script>

<style scoped lang="scss">
.dashboard-page {
  .page-title {
    font-size: 20px;
    font-weight: 600;
    margin: 0 0 20px 0;
    color: #333;
  }
  
  .stats-cards {
    margin-bottom: 20px;
    
    .stat-card {
      .stat-content {
        display: flex;
        align-items: center;
        justify-content: space-between;
        
        .stat-info {
          .stat-value {
            font-size: 32px;
            font-weight: 700;
            color: #333;
            line-height: 1.2;
          }
          
          .stat-label {
            font-size: 14px;
            color: #666;
            margin-top: 5px;
          }
        }
        
        .stat-icon {
          opacity: 0.5;
        }
      }
      
      &.users-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        
        .stat-value, .stat-label {
          color: #fff !important;
        }
        
        .stat-icon {
          color: #fff;
        }
      }
      
      &.strategies-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border: none;
        
        .stat-value, .stat-label {
          color: #fff !important;
        }
        
        .stat-icon {
          color: #fff;
        }
      }
      
      &.pending-card {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        border: none;
        
        .stat-value, .stat-label {
          color: #fff !important;
        }
        
        .stat-icon {
          color: #fff;
        }
      }
      
      &.comments-card {
        background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
        border: none;
        
        .stat-value, .stat-label {
          color: #fff !important;
        }
        
        .stat-icon {
          color: #fff;
        }
      }
    }
  }
  
  .dashboard-content {
    :deep(.el-card__header) {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
  }
}
</style>
