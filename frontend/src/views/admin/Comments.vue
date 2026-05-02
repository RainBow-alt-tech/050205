<template>
  <div class="comments-page">
    <h2 class="page-title">评论管理</h2>
    
    <el-card>
      <el-tabs v-model="activeTab" class="comments-tabs">
        <el-tab-pane label="待审核" name="pending">
          <el-table :data="commentList" v-loading="loading" stripe>
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="user_name" label="评论者" width="120" />
            <el-table-column prop="content" label="评论内容" min-width="250" show-overflow-tooltip>
              <template #default="{ row }">
                <div class="comment-content">
                  {{ row.content }}
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="strategy_title" label="相关攻略" min-width="150" show-overflow-tooltip />
            <el-table-column prop="created_at" label="评论时间" width="180">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" fixed="right">
              <template #default="{ row }">
                <el-button type="success" link size="small" @click="handleApprove(row)">通过</el-button>
                <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        
        <el-tab-pane label="已审核" name="approved">
          <el-table :data="approvedList" v-loading="loading" stripe>
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="user_name" label="评论者" width="120" />
            <el-table-column prop="content" label="评论内容" min-width="250" show-overflow-tooltip>
              <template #default="{ row }">
                <div class="comment-content">
                  {{ row.content }}
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="strategy_title" label="相关攻略" min-width="150" show-overflow-tooltip />
            <el-table-column prop="created_at" label="评论时间" width="180">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100" fixed="right">
              <template #default="{ row }">
                <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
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
import { ElMessage, ElMessageBox } from 'element-plus'
import * as adminApi from '@/api/admin'
import dayjs from 'dayjs'

const loading = ref(false)
const activeTab = ref('pending')
const commentList = ref([])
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

const loadPendingComments = async () => {
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize
    }
    const res = await adminApi.getUnapprovedComments(params)
    commentList.value = res.data?.items || []
    pagination.total = res.data?.total || 0
  } catch (error) {
    console.error('获取待审核评论失败:', error)
  }
}

const loadApprovedComments = async () => {
  try {
    approvedList.value = []
  } catch (error) {
    console.error('获取已审核评论失败:', error)
  }
}

const loadData = async () => {
  loading.value = true
  try {
    if (activeTab.value === 'pending') {
      await loadPendingComments()
    } else {
      await loadApprovedComments()
    }
  } finally {
    loading.value = false
  }
}

const handleApprove = async (row) => {
  try {
    await ElMessageBox.confirm('确定要通过该评论吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'success'
    })
    await adminApi.approveComment(row.id)
    ElMessage.success('审核通过')
    loadData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('审核失败:', error)
      ElMessage.error('审核失败')
    }
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该评论吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await adminApi.deleteCommentAdmin(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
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
.comments-page {
  .page-title {
    font-size: 20px;
    font-weight: 600;
    margin: 0 0 20px 0;
    color: #333;
  }
  
  .comment-content {
    max-height: 60px;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    line-height: 1.5;
  }
  
  .pagination {
    margin-top: 20px;
    justify-content: flex-end;
  }
}
</style>
