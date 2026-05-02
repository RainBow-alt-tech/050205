<template>
  <MainLayout>
    <div class="home-page">
      <section class="hero-section">
        <div class="hero-content">
          <h1 class="hero-title">发现世界，分享美好旅程</h1>
          <p class="hero-subtitle">探索最热门的旅游目的地，分享您的旅行经历</p>
          <div class="hero-search">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索目的地、攻略..."
              size="large"
              :prefix-icon="Search"
              class="search-input"
            >
              <template #append>
                <el-button type="primary" @click="handleSearch">搜索</el-button>
              </template>
            </el-input>
          </div>
        </div>
      </section>

      <section class="section recommended-destinations">
        <div class="container">
          <div class="section-header">
            <h2 class="section-title">热门目的地</h2>
            <router-link to="/destinations" class="view-more">查看更多 <el-icon><ArrowRight /></el-icon></router-link>
          </div>
          <div class="grid-4" v-if="destinations.length > 0">
            <DestinationCard v-for="dest in destinations" :key="dest.id" :destination="dest" />
          </div>
          <el-empty v-else description="暂无数据" />
        </div>
      </section>

      <section class="section latest-strategies">
        <div class="container">
          <div class="section-header">
            <h2 class="section-title">最新攻略</h2>
            <router-link to="/strategies" class="view-more">查看更多 <el-icon><ArrowRight /></el-icon></router-link>
          </div>
          <div class="grid-4" v-if="strategies.length > 0">
            <StrategyCard v-for="strategy in strategies" :key="strategy.id" :strategy="strategy" />
          </div>
          <el-empty v-else description="暂无数据" />
        </div>
      </section>

      <section class="section features">
        <div class="container">
          <div class="features-grid">
            <div class="feature-item">
              <div class="feature-icon">
                <el-icon size="40"><Location /></el-icon>
              </div>
              <h3>目的地指南</h3>
              <p>发现全球热门目的地，获取详细旅游信息和推荐</p>
            </div>
            <div class="feature-item">
              <div class="feature-icon">
                <el-icon size="40"><EditPen /></el-icon>
              </div>
              <h3>原创攻略</h3>
              <p>分享您的旅行经历，发布独家攻略内容</p>
            </div>
            <div class="feature-item">
              <div class="feature-icon">
                <el-icon size="40"><ChatDotRound /></el-icon>
              </div>
              <h3>社交互动</h3>
              <p>点赞、评论、收藏、关注，与其他旅行者互动</p>
            </div>
            <div class="feature-item">
              <div class="feature-icon">
                <el-icon size="40"><Tools /></el-icon>
              </div>
              <h3>出行工具</h3>
              <p>行程规划、预算计算，让旅行更轻松</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  </MainLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import MainLayout from '@/components/MainLayout.vue'
import DestinationCard from '@/components/DestinationCard.vue'
import StrategyCard from '@/components/StrategyCard.vue'
import { getDestinations } from '@/api/destination'
import { getStrategies } from '@/api/strategy'

const router = useRouter()
const searchKeyword = ref('')
const destinations = ref([])
const strategies = ref([])

function handleSearch() {
  if (searchKeyword.value.trim()) {
    router.push({ path: '/strategies', query: { keyword: searchKeyword.value } })
  }
}

async function fetchData() {
  try {
    const [destRes, strategyRes] = await Promise.all([
      getDestinations({ page: 1, page_size: 8, is_recommended: true }),
      getStrategies({ page: 1, page_size: 8 })
    ])
    destinations.value = destRes.data?.items || []
    strategies.value = strategyRes.data?.items || []
  } catch (error) {
    console.error('获取数据失败:', error)
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped lang="scss">
.home-page {
  .hero-section {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 80px 0;
    text-align: center;
    color: #fff;
    
    .hero-title {
      font-size: 42px;
      font-weight: 700;
      margin-bottom: 20px;
    }
    
    .hero-subtitle {
      font-size: 18px;
      opacity: 0.9;
      margin-bottom: 40px;
    }
    
    .hero-search {
      max-width: 600px;
      margin: 0 auto;
      
      .search-input {
        :deep(.el-input__wrapper) {
          box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
        }
      }
    }
  }
  
  .section {
    padding: 60px 0;
    
    .section-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 30px;
      
      .section-title {
        font-size: 28px;
        font-weight: 600;
        color: #303133;
        margin: 0;
      }
      
      .view-more {
        color: #409eff;
        display: flex;
        align-items: center;
        gap: 4px;
        
        &:hover {
          text-decoration: underline;
        }
      }
    }
  }
  
  .recommended-destinations {
    background: #fff;
  }
  
  .latest-strategies {
    background: #f5f7fa;
  }
  
  .grid-4 {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 24px;
    
    @media (max-width: 1200px) {
      grid-template-columns: repeat(3, 1fr);
    }
    
    @media (max-width: 992px) {
      grid-template-columns: repeat(2, 1fr);
    }
    
    @media (max-width: 576px) {
      grid-template-columns: 1fr;
    }
  }
  
  .features {
    background: #fff;
    
    .features-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 40px;
      text-align: center;
      
      @media (max-width: 992px) {
        grid-template-columns: repeat(2, 1fr);
      }
      
      @media (max-width: 576px) {
        grid-template-columns: 1fr;
      }
      
      .feature-item {
        .feature-icon {
          width: 80px;
          height: 80px;
          margin: 0 auto 20px;
          background: linear-gradient(135deg, #e6f2ff 0%, #d9e8ff 100%);
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          color: #409eff;
        }
        
        h3 {
          font-size: 18px;
          font-weight: 600;
          margin-bottom: 10px;
          color: #303133;
        }
        
        p {
          color: #909399;
          line-height: 1.6;
        }
      }
    }
  }
}
</style>
