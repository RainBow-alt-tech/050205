<template>
  <MainLayout>
    <div class="user-center-page container">
      <el-row :gutter="20">
        <el-col :span="6" class="sidebar-col">
          <el-card class="user-card">
            <div class="user-info">
              <el-avatar :size="80" class="user-avatar">
                <template v-if="userStore.user?.avatar">
                  <img :src="userStore.user.avatar" />
                </template>
                <template v-else>{{ userStore.user?.nickname?.charAt(0) || 'U' }}</template>
              </el-avatar>
              <h3 class="user-name">{{ userStore.user?.nickname || userStore.user?.username }}</h3>
              <p class="user-username">@{{ userStore.user?.username }}</p>
              <p class="user-bio" v-if="userStore.user?.bio">{{ userStore.user.bio }}</p>
            </div>
            
            <el-menu
              :default-active="activeMenu"
              router
              background-color="#fff"
              text-color="#606266"
              active-text-color="#409eff"
              class="user-menu"
            >
              <el-menu-item index="/user/profile">
                <el-icon><User /></el-icon>
                <span>个人资料</span>
              </el-menu-item>
              <el-menu-item index="/user/my-strategies">
                <el-icon><Document /></el-icon>
                <span>我的攻略</span>
              </el-menu-item>
              <el-menu-item index="/user/my-favorites">
                <el-icon><Star /></el-icon>
                <span>我的收藏</span>
              </el-menu-item>
              <el-menu-item index="/user/my-followers">
                <el-icon><Connection /></el-icon>
                <span>我的关注</span>
              </el-menu-item>
            </el-menu>
          </el-card>
        </el-col>
        
        <el-col :span="18" class="content-col">
          <router-view />
        </el-col>
      </el-row>
    </div>
  </MainLayout>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import MainLayout from '@/components/MainLayout.vue'
import { useUserStore } from '@/store/user'

const route = useRoute()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)
</script>

<style scoped lang="scss">
.user-center-page {
  padding: 20px 0;
  
  .sidebar-col {
    @media (max-width: 992px) {
      margin-bottom: 20px;
    }
  }
  
  .user-card {
    padding: 20px;
    
    .user-info {
      text-align: center;
      margin-bottom: 20px;
      padding-bottom: 20px;
      border-bottom: 1px solid #ebeef5;
      
      .user-avatar {
        margin-bottom: 15px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: #fff;
        font-size: 32px;
      }
      
      .user-name {
        font-size: 18px;
        font-weight: 600;
        color: #303133;
        margin: 0 0 5px;
      }
      
      .user-username {
        font-size: 13px;
        color: #909399;
        margin: 0 0 10px;
      }
      
      .user-bio {
        font-size: 13px;
        color: #606266;
        margin: 0;
        line-height: 1.5;
      }
    }
    
    .user-menu {
      border: none;
      
      :deep(.el-menu-item) {
        height: 48px;
        line-height: 48px;
        border-radius: 6px;
        margin-bottom: 4px;
        
        &:hover {
          background-color: #ecf5ff;
        }
        
        &.is-active {
          background-color: #ecf5ff;
          color: #409eff;
        }
      }
    }
  }
  
  .content-col {
    @media (max-width: 992px) {
      width: 100%;
    }
  }
}
</style>
