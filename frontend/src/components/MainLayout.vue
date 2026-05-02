<template>
  <div class="main-layout">
    <Header />
    <main class="main-content">
      <slot />
    </main>
    <el-footer class="footer">
      <div class="container">
        <div class="footer-content">
          <div class="footer-section">
            <h3>旅游攻略平台</h3>
            <p>发现世界，分享美好旅程</p>
          </div>
          <div class="footer-section">
            <h4>快速链接</h4>
            <router-link to="/destinations">目的地</router-link>
            <router-link to="/strategies">攻略</router-link>
            <router-link to="/travel-tools">出行工具</router-link>
          </div>
          <div class="footer-section">
            <h4>关于我们</h4>
            <span>联系方式：support@travel.com</span>
            <span>工作时间：9:00 - 18:00</span>
          </div>
        </div>
        <div class="footer-bottom">
          <p>&copy; 2024 旅游攻略平台. All rights reserved.</p>
        </div>
      </div>
    </el-footer>
  </div>
</template>

<script setup>
import Header from './Header.vue'
</script>

<style scoped lang="scss">
.main-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.main-content {
  flex: 1;
  padding: 20px 0;
}

.footer {
  background: #303133;
  color: #cfd3dc;
  height: auto !important;
  padding: 30px 0 20px;
  
  .footer-content {
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 20px;
    padding-bottom: 20px;
    border-bottom: 1px solid #4a4b4f;
  }
  
  .footer-section {
    display: flex;
    flex-direction: column;
    gap: 10px;
    
    h3 {
      color: #fff;
      margin: 0;
      font-size: 18px;
    }
    
    h4 {
      color: #fff;
      margin: 0;
      font-size: 16px;
    }
    
    a, span {
      color: #cfd3dc;
      transition: color 0.3s;
      
      &:hover {
        color: #409eff;
      }
    }
  }
  
  .footer-bottom {
    text-align: center;
    padding-top: 20px;
    color: #909399;
  }
}
</style>
