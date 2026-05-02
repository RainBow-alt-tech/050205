<template>
  <el-header class="header">
    <div class="header-content container flex-between">
      <div class="logo" @click="$router.push('/')">
        <el-icon size="32" color="#409eff"><Location /></el-icon>
        <span class="logo-text">旅游攻略平台</span>
      </div>
      
      <nav class="nav-menu">
        <router-link to="/" class="nav-item">首页</router-link>
        <router-link to="/destinations" class="nav-item">目的地</router-link>
        <router-link to="/strategies" class="nav-item">攻略</router-link>
        <router-link to="/travel-tools" class="nav-item">出行工具</router-link>
      </nav>
      
      <div class="user-actions">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索目的地/攻略"
          prefix-icon="Search"
          clearable
          style="width: 200px; margin-right: 15px"
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />
        
        <template v-if="userStore.isLoggedIn">
          <el-button type="primary" @click="$router.push('/strategy/create')">
            <el-icon><EditPen /></el-icon>
            发布攻略
          </el-button>
          
          <el-dropdown trigger="click" @command="handleCommand">
            <div class="user-info">
              <el-avatar :size="36" class="avatar">
                <template v-if="userStore.user?.avatar">
                  <img :src="userStore.user.avatar" />
                </template>
                <template v-else>{{ userStore.user?.nickname?.charAt(0) || 'U' }}</template>
              </el-avatar>
              <span class="username">{{ userStore.user?.nickname || userStore.user?.username }}</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="my-strategies">我的攻略</el-dropdown-item>
                <el-dropdown-item command="my-favorites">我的收藏</el-dropdown-item>
                <el-dropdown-item v-if="userStore.isAdmin" command="admin">后台管理</el-dropdown-item>
                <el-dropdown-item divided command="logout" style="color: #f56c6c">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        
        <template v-else>
          <el-button @click="$router.push('/login')">登录</el-button>
          <el-button type="primary" @click="$router.push('/register')">注册</el-button>
        </template>
      </div>
    </div>
  </el-header>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()
const searchKeyword = ref('')

function handleSearch() {
  if (searchKeyword.value.trim()) {
    router.push({ path: '/strategies', query: { keyword: searchKeyword.value } })
  }
}

function handleCommand(command) {
  switch (command) {
    case 'profile':
      router.push('/user/profile')
      break
    case 'my-strategies':
      router.push('/user/my-strategies')
      break
    case 'my-favorites':
      router.push('/user/my-favorites')
      break
    case 'admin':
      router.push('/admin/dashboard')
      break
    case 'logout':
      ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        userStore.handleLogout()
        ElMessage.success('已退出登录')
        router.push('/')
      }).catch(() => {})
      break
  }
}
</script>

<style scoped lang="scss">
.header {
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  height: 60px !important;
  padding: 0;
  
  .header-content {
    height: 100%;
  }
  
  .logo {
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    
    .logo-text {
      font-size: 20px;
      font-weight: 600;
      color: #303133;
    }
  }
  
  .nav-menu {
    display: flex;
    gap: 30px;
    
    .nav-item {
      color: #606266;
      font-size: 16px;
      padding: 8px 0;
      transition: color 0.3s;
      
      &:hover,
      &.router-link-active {
        color: #409eff;
      }
    }
  }
  
  .user-actions {
    display: flex;
    align-items: center;
    
    .user-info {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      
      .avatar {
        background: #409eff;
        color: #fff;
      }
      
      .username {
        max-width: 100px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        color: #606266;
      }
    }
  }
}
</style>
