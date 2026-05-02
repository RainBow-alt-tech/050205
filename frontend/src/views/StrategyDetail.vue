<template>
  <MainLayout>
    <div class="strategy-detail-page container" v-loading="loading">
      <template v-if="strategy">
        <div class="strategy-header">
          <h1 class="strategy-title">{{ strategy.title }}</h1>
          <div class="strategy-meta">
            <span class="meta-item">
              <el-icon><View /></el-icon>
              浏览 {{ strategy.view_count || 0 }}
            </span>
            <span class="meta-item">
              <el-icon><Like /></el-icon>
              点赞 {{ strategy.like_count || 0 }}
            </span>
            <span class="meta-item">
              <el-icon><ChatDotRound /></el-icon>
              评论 {{ strategy.comment_count || 0 }}
            </span>
            <span class="meta-item" v-if="strategy.created_at">
              <el-icon><Clock /></el-icon>
              {{ formatDate(strategy.created_at) }}
            </span>
          </div>
        </div>
        
        <div class="strategy-cover" v-if="strategy.cover_image">
          <img :src="strategy.cover_image" :alt="strategy.title" />
        </div>
        
        <div class="strategy-info">
          <div class="info-row">
            <div class="info-item" v-if="strategy.days">
              <span class="info-label">出行天数</span>
              <span class="info-value">{{ strategy.days }} 天</span>
            </div>
            <div class="info-item" v-if="strategy.budget">
              <span class="info-label">预算</span>
              <span class="info-value">¥{{ strategy.budget }}</span>
            </div>
            <div class="info-item" v-if="strategy.travel_type">
              <span class="info-label">出行类型</span>
              <span class="info-value">{{ strategy.travel_type }}</span>
            </div>
            <div class="info-item" v-if="strategy.difficulty">
              <span class="info-label">难度</span>
              <span class="info-value">{{ getDifficultyText(strategy.difficulty) }}</span>
            </div>
          </div>
          
          <div class="info-tags" v-if="strategy.tags">
            <el-tag v-for="(tag, index) in tagsArray" :key="index" size="small" type="info" effect="plain">
              {{ tag }}
            </el-tag>
          </div>
        </div>
        
        <div class="strategy-actions" v-if="userStore.isLoggedIn">
          <el-button
            :type="isLiked ? 'danger' : 'default'"
            :icon="isLiked ? 'HeartFilled' : 'Heart'"
            @click="handleLike"
          >
            {{ isLiked ? '已点赞' : '点赞' }}
          </el-button>
          <el-button
            :type="isFavorited ? 'warning' : 'default'"
            :icon="isFavorited ? 'StarFilled' : 'Star'"
            @click="handleFavorite"
          >
            {{ isFavorited ? '已收藏' : '收藏' }}
          </el-button>
          <el-button :icon="Share">分享</el-button>
        </div>
        
        <div class="strategy-content">
          <h3 class="section-title">攻略内容</h3>
          <div class="content-html" v-html="strategy.content"></div>
        </div>
        
        <div class="strategy-comments">
          <h3 class="section-title">评论 ({{ comments.length }})</h3>
          
          <div class="comment-input" v-if="userStore.isLoggedIn">
            <el-input
              v-model="newComment"
              type="textarea"
              :rows="3"
              placeholder="发表您的评论..."
              maxlength="500"
              show-word-limit
            />
            <div class="comment-actions">
              <el-button type="primary" :loading="commentLoading" @click="submitComment">
                发表评论
              </el-button>
            </div>
          </div>
          
          <div class="comment-login-hint" v-else>
            <el-button type="primary" link @click="$router.push('/login')">
              登录后发表评论
            </el-button>
          </div>
          
          <div class="comments-list">
            <div v-for="comment in comments" :key="comment.id" class="comment-item">
              <div class="comment-header">
                <el-avatar :size="40">
                  {{ comment.user?.username?.charAt(0) || 'U' }}
                </el-avatar>
                <div class="comment-user-info">
                  <span class="username">{{ comment.user?.username || '匿名用户' }}</span>
                  <span class="time">{{ formatDate(comment.created_at) }}</span>
                </div>
              </div>
              <div class="comment-content">{{ comment.content }}</div>
              <div class="comment-footer">
                <span class="like-btn cursor-pointer">
                  <el-icon><Like /></el-icon>
                  {{ comment.like_count || 0 }}
                </span>
              </div>
            </div>
            
            <el-empty v-if="comments.length === 0" description="暂无评论，快来抢沙发吧！" />
          </div>
        </div>
      </template>
      
      <el-empty v-else-if="!loading" description="攻略不存在或已被删除" />
    </div>
  </MainLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'
import MainLayout from '@/components/MainLayout.vue'
import { getStrategy, toggleLike, toggleFavorite, checkLikeStatus, checkFavoriteStatus } from '@/api/strategy'
import { getComments, createComment } from '@/api/comment'
import { useUserStore } from '@/store/user'

const route = useRoute()
const userStore = useUserStore()

const loading = ref(false)
const strategy = ref(null)
const comments = ref([])
const newComment = ref('')
const commentLoading = ref(false)
const isLiked = ref(false)
const isFavorited = ref(false)

const tagsArray = computed(() => {
  if (!strategy.value?.tags) return []
  if (typeof strategy.value.tags === 'string') {
    return strategy.value.tags.split(',').filter(t => t.trim())
  }
  return strategy.value.tags
})

function formatDate(date) {
  if (!date) return ''
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

function getDifficultyText(difficulty) {
  const map = { 1: '简单', 2: '一般', 3: '中等', 4: '较难', 5: '困难' }
  return map[difficulty] || '一般'
}

async function fetchStrategy() {
  loading.value = true
  try {
    const strategyId = route.params.id
    const response = await getStrategy(strategyId)
    strategy.value = response.data
    
    if (userStore.isLoggedIn) {
      await checkSocialStatus()
    }
    
    await fetchComments()
  } catch (error) {
    console.error('获取攻略详情失败:', error)
  } finally {
    loading.value = false
  }
}

async function fetchComments() {
  try {
    const response = await getComments({
      strategy_id: route.params.id,
      page: 1,
      page_size: 100
    })
    comments.value = response.data?.items || []
  } catch (error) {
    console.error('获取评论失败:', error)
  }
}

async function checkSocialStatus() {
  try {
    const strategyId = route.params.id
    const [likeRes, favoriteRes] = await Promise.all([
      checkLikeStatus(strategyId),
      checkFavoriteStatus(strategyId)
    ])
    isLiked.value = likeRes.data?.liked || false
    isFavorited.value = favoriteRes.data?.favorited || false
  } catch (error) {
    console.error('检查社交状态失败:', error)
  }
}

async function handleLike() {
  try {
    const response = await toggleLike(route.params.id)
    isLiked.value = response.data?.liked || false
    if (strategy.value) {
      strategy.value.like_count = (strategy.value.like_count || 0) + (isLiked.value ? 1 : -1)
    }
    ElMessage.success(isLiked.value ? '点赞成功' : '取消点赞成功')
  } catch (error) {
    console.error('操作失败:', error)
  }
}

async function handleFavorite() {
  try {
    const response = await toggleFavorite(route.params.id)
    isFavorited.value = response.data?.favorited || false
    if (strategy.value) {
      strategy.value.favorite_count = (strategy.value.favorite_count || 0) + (isFavorited.value ? 1 : -1)
    }
    ElMessage.success(isFavorited.value ? '收藏成功' : '取消收藏成功')
  } catch (error) {
    console.error('操作失败:', error)
  }
}

async function submitComment() {
  if (!newComment.value.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }
  
  commentLoading.value = true
  try {
    await createComment({
      strategy_id: route.params.id,
      content: newComment.value.trim()
    })
    ElMessage.success('评论发表成功')
    newComment.value = ''
    await fetchComments()
  } catch (error) {
    console.error('发表评论失败:', error)
  } finally {
    commentLoading.value = false
  }
}

onMounted(() => {
  fetchStrategy()
})
</script>

<style scoped lang="scss">
.strategy-detail-page {
  padding: 20px 0;
  max-width: 900px;
  margin: 0 auto;
  
  .strategy-header {
    margin-bottom: 30px;
    
    .strategy-title {
      font-size: 28px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 16px;
      line-height: 1.4;
    }
    
    .strategy-meta {
      display: flex;
      flex-wrap: wrap;
      gap: 20px;
      color: #909399;
      font-size: 14px;
      
      .meta-item {
        display: flex;
        align-items: center;
        gap: 4px;
      }
    }
  }
  
  .strategy-cover {
    margin-bottom: 30px;
    border-radius: 8px;
    overflow: hidden;
    
    img {
      width: 100%;
      max-height: 400px;
      object-fit: cover;
    }
  }
  
  .strategy-info {
    background: #f5f7fa;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 30px;
    
    .info-row {
      display: flex;
      flex-wrap: wrap;
      gap: 30px;
      margin-bottom: 15px;
      
      .info-item {
        .info-label {
          color: #909399;
          font-size: 13px;
          display: block;
          margin-bottom: 4px;
        }
        
        .info-value {
          color: #303133;
          font-size: 15px;
          font-weight: 500;
        }
      }
    }
    
    .info-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
  }
  
  .strategy-actions {
    display: flex;
    gap: 12px;
    margin-bottom: 30px;
  }
  
  .strategy-content {
    background: #fff;
    border-radius: 8px;
    padding: 24px;
    margin-bottom: 40px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    
    .section-title {
      font-size: 18px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 20px;
      padding-bottom: 12px;
      border-bottom: 1px solid #ebeef5;
    }
    
    .content-html {
      line-height: 1.8;
      color: #606266;
      font-size: 15px;
      
      img {
        max-width: 100%;
        border-radius: 4px;
      }
    }
  }
  
  .strategy-comments {
    background: #fff;
    border-radius: 8px;
    padding: 24px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    
    .section-title {
      font-size: 18px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 20px;
      padding-bottom: 12px;
      border-bottom: 1px solid #ebeef5;
    }
    
    .comment-input {
      margin-bottom: 30px;
      
      .comment-actions {
        margin-top: 12px;
        text-align: right;
      }
    }
    
    .comment-login-hint {
      text-align: center;
      padding: 20px;
      margin-bottom: 20px;
      background: #f5f7fa;
      border-radius: 8px;
    }
    
    .comments-list {
      .comment-item {
        padding: 16px 0;
        border-bottom: 1px solid #ebeef5;
        
        &:last-child {
          border-bottom: none;
        }
        
        .comment-header {
          display: flex;
          align-items: center;
          gap: 12px;
          margin-bottom: 12px;
          
          .comment-user-info {
            display: flex;
            flex-direction: column;
            gap: 2px;
            
            .username {
              font-weight: 500;
              color: #303133;
            }
            
            .time {
              font-size: 12px;
              color: #909399;
            }
          }
        }
        
        .comment-content {
          color: #606266;
          line-height: 1.6;
          margin-bottom: 10px;
        }
        
        .comment-footer {
          display: flex;
          gap: 16px;
          
          .like-btn {
            color: #909399;
            font-size: 13px;
            display: flex;
            align-items: center;
            gap: 4px;
            
            &:hover {
              color: #409eff;
            }
          }
        }
      }
    }
  }
}
</style>
