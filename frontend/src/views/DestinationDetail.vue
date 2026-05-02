<template>
  <MainLayout>
    <div class="destination-detail-page container" v-loading="loading">
      <template v-if="destination">
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/destinations' }">目的地</el-breadcrumb-item>
          <el-breadcrumb-item>{{ destination.name }}</el-breadcrumb-item>
        </el-breadcrumb>
        
        <div class="destination-header">
          <div class="destination-cover">
            <img :src="destination.cover_image || defaultCover" :alt="destination.name" />
          </div>
          <div class="destination-info">
            <h1 class="destination-name">
              {{ destination.name }}
              <span v-if="destination.name_en" class="name-en">{{ destination.name_en }}</span>
              <el-tag v-if="destination.is_recommended" type="warning" effect="dark">推荐</el-tag>
            </h1>
            
            <div class="info-meta" v-if="destination.city || destination.province">
              <el-icon><Location /></el-icon>
              <span>{{ [destination.city, destination.province, destination.country].filter(Boolean).join(' / ') }}</span>
            </div>
            
            <div class="info-stats">
              <div class="stat-item">
                <span class="stat-value">{{ destination.rating || 0.0 }}</span>
                <span class="stat-label">评分</span>
              </div>
              <div class="stat-item">
                <span class="stat-value">{{ destination.view_count || 0 }}</span>
                <span class="stat-label">浏览</span>
              </div>
              <div class="stat-item" v-if="destination.suggested_days">
                <span class="stat-value">{{ destination.suggested_days }}</span>
                <span class="stat-label">建议天数</span>
              </div>
              <div class="stat-item" v-if="destination.average_budget">
                <span class="stat-value">¥{{ destination.average_budget }}</span>
                <span class="stat-label">人均预算</span>
              </div>
            </div>
            
            <div class="info-tags" v-if="destination.tags">
              <el-tag v-for="(tag, index) in tagsArray" :key="index" size="small" effect="plain">
                {{ tag }}
              </el-tag>
            </div>
            
            <div class="info-actions">
              <el-button type="primary" size="large">
                <el-icon><EditPen /></el-icon>
                写攻略
              </el-button>
              <el-button size="large">
                <el-icon><Plus /></el-icon>
                添加收藏
              </el-button>
            </div>
          </div>
        </div>
        
        <el-tabs v-model="activeTab" class="detail-tabs">
          <el-tab-pane label="目的地介绍" name="intro">
            <div class="tab-content">
              <div class="section" v-if="destination.best_time">
                <h3 class="section-title">最佳旅游时间</h3>
                <p class="section-content">{{ destination.best_time }}</p>
              </div>
              <div class="section" v-if="destination.description">
                <h3 class="section-title">目的地简介</h3>
                <div class="section-content description" v-html="destination.description"></div>
              </div>
              <div class="section" v-else>
                <el-empty description="暂无详细介绍" />
              </div>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="相关攻略" name="strategies">
            <div class="tab-content">
              <div class="strategies-grid" v-if="relatedStrategies.length > 0">
                <StrategyCard v-for="strategy in relatedStrategies" :key="strategy.id" :strategy="strategy" />
              </div>
              <el-empty v-else description="暂无相关攻略" />
            </div>
          </el-tab-pane>
        </el-tabs>
      </template>
      
      <el-empty v-else-if="!loading" description="目的地不存在" />
    </div>
  </MainLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import MainLayout from '@/components/MainLayout.vue'
import StrategyCard from '@/components/StrategyCard.vue'
import { getDestination } from '@/api/destination'
import { getStrategies } from '@/api/strategy'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const destination = ref(null)
const activeTab = ref('intro')
const relatedStrategies = ref([])

const defaultCover = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=beautiful%20travel%20destination%20landmark&image_size=landscape_4_3'

const tagsArray = computed(() => {
  if (!destination.value?.tags) return []
  if (typeof destination.value.tags === 'string') {
    return destination.value.tags.split(',').filter(t => t.trim())
  }
  return destination.value.tags
})

async function fetchDestination() {
  loading.value = true
  try {
    const response = await getDestination(route.params.id)
    destination.value = response.data
    
    await fetchRelatedStrategies()
  } catch (error) {
    console.error('获取目的地详情失败:', error)
  } finally {
    loading.value = false
  }
}

async function fetchRelatedStrategies() {
  try {
    const response = await getStrategies({
      page: 1,
      page_size: 8,
      destination_id: route.params.id
    })
    relatedStrategies.value = response.data?.items || []
  } catch (error) {
    console.error('获取相关攻略失败:', error)
  }
}

onMounted(() => {
  fetchDestination()
})
</script>

<style scoped lang="scss">
.destination-detail-page {
  padding: 20px 0;
  
  .breadcrumb {
    margin-bottom: 20px;
  }
  
  .destination-header {
    display: flex;
    gap: 30px;
    margin-bottom: 30px;
    background: #fff;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
    
    @media (max-width: 992px) {
      flex-direction: column;
    }
    
    .destination-cover {
      width: 400px;
      height: 280px;
      border-radius: 8px;
      overflow: hidden;
      flex-shrink: 0;
      
      @media (max-width: 992px) {
        width: 100%;
        height: 250px;
      }
      
      img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
    }
    
    .destination-info {
      flex: 1;
      
      .destination-name {
        font-size: 28px;
        font-weight: 600;
        color: #303133;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 12px;
        flex-wrap: wrap;
        
        .name-en {
          font-size: 16px;
          font-weight: 400;
          color: #909399;
        }
      }
      
      .info-meta {
        display: flex;
        align-items: center;
        gap: 6px;
        color: #606266;
        margin-bottom: 20px;
      }
      
      .info-stats {
        display: flex;
        gap: 40px;
        margin-bottom: 20px;
        
        .stat-item {
          text-align: center;
          
          .stat-value {
            display: block;
            font-size: 24px;
            font-weight: 600;
            color: #409eff;
            margin-bottom: 4px;
          }
          
          .stat-label {
            font-size: 13px;
            color: #909399;
          }
        }
      }
      
      .info-tags {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-bottom: 24px;
      }
      
      .info-actions {
        display: flex;
        gap: 12px;
      }
    }
  }
  
  .detail-tabs {
    background: #fff;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
    
    .tab-content {
      padding: 20px 0;
      
      .section {
        margin-bottom: 30px;
        
        .section-title {
          font-size: 18px;
          font-weight: 600;
          color: #303133;
          margin-bottom: 16px;
          padding-bottom: 12px;
          border-bottom: 2px solid #409eff;
          display: inline-block;
        }
        
        .section-content {
          color: #606266;
          line-height: 1.8;
          
          &.description {
            img {
              max-width: 100%;
              border-radius: 4px;
            }
          }
        }
      }
      
      .strategies-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 20px;
        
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
    }
  }
}
</style>
