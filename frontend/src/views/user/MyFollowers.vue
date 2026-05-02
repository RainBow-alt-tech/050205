<template>
  <el-card class="my-followers-card">
    <template #header>
      <span class="card-title">我的关注</span>
    </template>
    
    <el-tabs v-model="activeTab" class="follow-tabs">
      <el-tab-pane label="我关注的" name="following">
        <div class="follow-list" v-loading="loading">
          <div v-if="following.length > 0" class="list-container">
            <div v-for="user in following" :key="user.id" class="follow-item">
              <div class="user-info" @click="goToUser(user)">
                <el-avatar :size="50" class="user-avatar">
                  <template v-if="user.avatar">
                    <img :src="user.avatar" />
                  </template>
                  <template v-else>{{ user.nickname?.charAt(0) || 'U' }}</template>
                </el-avatar>
                <div class="user-detail">
                  <h4 class="user-name">{{ user.nickname || user.username }}</h4>
                  <p class="user-bio" v-if="user.bio">{{ user.bio }}</p>
                </div>
              </div>
              <el-button size="small" type="danger" @click="handleUnfollow(user)">
                取消关注
              </el-button>
            </div>
          </div>
          <el-empty v-else description="暂无关注的用户" />
        </div>
      </el-tab-pane>
      
      <el-tab-pane label="关注我的" name="followers">
        <div class="follow-list" v-loading="loading">
          <div v-if="followers.length > 0" class="list-container">
            <div v-for="user in followers" :key="user.id" class="follow-item">
              <div class="user-info" @click="goToUser(user)">
                <el-avatar :size="50" class="user-avatar">
                  <template v-if="user.avatar">
                    <img :src="user.avatar" />
                  </template>
                  <template v-else>{{ user.nickname?.charAt(0) || 'U' }}</template>
                </el-avatar>
                <div class="user-detail">
                  <h4 class="user-name">{{ user.nickname || user.username }}</h4>
                  <p class="user-bio" v-if="user.bio">{{ user.bio }}</p>
                </div>
              </div>
              <el-button 
                size="small" 
                :type="isFollowing(user.id) ? 'danger' : 'primary'"
                @click="handleFollowToggle(user)"
              >
                {{ isFollowing(user.id) ? '取消关注' : '关注' }}
              </el-button>
            </div>
          </div>
          <el-empty v-else description="暂无关注你的用户" />
        </div>
      </el-tab-pane>
    </el-tabs>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRouter } from 'vue-router'
import * as userApi from '@/api/user'

const router = useRouter()
const activeTab = ref('following')
const loading = ref(false)
const following = ref([])
const followers = ref([])
const followingIds = ref([])

const isFollowing = (userId) => {
  return followingIds.value.includes(userId)
}

const loadFollowing = async () => {
  try {
    const res = await userApi.getFollowing()
    following.value = res.data || []
    followingIds.value = following.value.map(u => u.id)
  } catch (error) {
    console.error('获取关注列表失败:', error)
  }
}

const loadFollowers = async () => {
  try {
    const res = await userApi.getFollowers()
    followers.value = res.data || []
  } catch (error) {
    console.error('获取粉丝列表失败:', error)
  }
}

const loadData = async () => {
  loading.value = true
  try {
    await Promise.all([loadFollowing(), loadFollowers()])
  } finally {
    loading.value = false
  }
}

const goToUser = (user) => {
  router.push(`/strategies?user_id=${user.id}`)
}

const handleUnfollow = async (user) => {
  try {
    await ElMessageBox.confirm('确定要取消关注该用户吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await userApi.unfollowUser(user.id)
    ElMessage.success('已取消关注')
    loadData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消关注失败:', error)
      ElMessage.error('取消关注失败')
    }
  }
}

const handleFollowToggle = async (user) => {
  try {
    if (isFollowing(user.id)) {
      await userApi.unfollowUser(user.id)
      ElMessage.success('已取消关注')
    } else {
      await userApi.followUser(user.id)
      ElMessage.success('关注成功')
    }
    loadData()
  } catch (error) {
    console.error('操作失败:', error)
    ElMessage.error('操作失败')
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped lang="scss">
.my-followers-card {
  .card-title {
    font-size: 18px;
    font-weight: 600;
  }
  
  .follow-tabs {
    :deep(.el-tabs__header) {
      margin-bottom: 20px;
    }
  }
  
  .follow-list {
    min-height: 200px;
  }
  
  .list-container {
    display: flex;
    flex-direction: column;
    gap: 15px;
  }
  
  .follow-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 15px;
    background: #f9f9f9;
    border-radius: 8px;
    transition: all 0.3s;
    
    &:hover {
      background: #f0f0f0;
    }
    
    .user-info {
      display: flex;
      align-items: center;
      gap: 15px;
      cursor: pointer;
      
      &:hover {
        .user-name {
          color: #409eff;
        }
      }
    }
    
    .user-avatar {
      cursor: pointer;
    }
    
    .user-detail {
      .user-name {
        margin: 0 0 5px 0;
        font-size: 16px;
        color: #333;
        transition: color 0.3s;
      }
      
      .user-bio {
        margin: 0;
        font-size: 14px;
        color: #666;
        max-width: 400px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
    }
  }
}
</style>
