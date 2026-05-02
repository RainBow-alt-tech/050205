<template>
  <el-card class="my-favorites-card">
    <template #header>
      <span class="card-title">我的收藏</span>
    </template>
    
    <div class="favorites-grid" v-loading="loading">
      <div v-if="favorites.length > 0" class="grid-container">
        <div v-for="item in favorites" :key="item.id" class="favorite-item">
          <el-card shadow="hover" class="strategy-card">
            <div class="card-image" @click="goToDetail(item)">
              <img 
                :src="item.cover_image || defaultCover" 
                :alt="item.title"
              />
            </div>
            <div class="card-content">
              <h3 class="card-title ellipsis" @click="goToDetail(item)">{{ item.title }}</h3>
              <p class="card-brief line-clamp-2" v-if="item.brief">{{ item.brief }}</p>
              <div class="card-info">
                <div class="info-item">
                  <el-icon size="14"><View /></el-icon>
                  <span>{{ item.view_count || 0 }}</span>
                </div>
                <div class="info-item">
                  <el-icon size="14"><Like /></el-icon>
                  <span>{{ item.like_count || 0 }}</span>
                </div>
              </div>
            </div>
          </el-card>
        </div>
      </div>
      
      <el-empty v-else description="暂无收藏的攻略" />
    </div>
    
    <el-pagination
      v-if="!loading && total > 0"
      v-model:current-page="currentPage"
      v-model:page-size="pageSize"
      :page-sizes="[12, 24, 36]"
      :total="total"
      layout="total, sizes, prev, pager, next"
      @size-change="fetchFavorites"
      @current-change="fetchFavorites"
      class="pagination"
    />
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getMyFavorites } from '@/api/strategy'

const router = useRouter()

const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(12)
const total = ref(0)
const favorites = ref([])

const defaultCover = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=beautiful%20travel%20scenery%20landscape%20photo&image_size=landscape_4_3'

function goToDetail(item) {
  router.push(`/strategies/${item.id}`)
}

async function fetchFavorites() {
  loading.value = true
  try {
    const response = await getMyFavorites({
      page: currentPage.value,
      page_size: pageSize.value
    })
    favorites.value = response.data?.items || []
    total.value = response.data?.total || 0
  } catch (error) {
    console.error('获取收藏列表失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchFavorites()
})
</script>

<style scoped lang="scss">
.my-favorites-card {
  .card-title {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
  }
  
  .favorites-grid {
    .grid-container {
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
    
    .favorite-item {
      .strategy-card {
        cursor: pointer;
        transition: transform 0.3s;
        
        &:hover {
          transform: translateY(-4px);
        }
        
        .card-image {
          height: 150px;
          overflow: hidden;
          
          img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            transition: transform 0.5s;
          }
          
          &:hover img {
            transform: scale(1.05);
          }
        }
        
        .card-content {
          padding: 12px;
          
          .card-title {
            font-size: 14px;
            font-weight: 600;
            color: #303133;
            margin-bottom: 6px;
            
            &:hover {
              color: #409eff;
            }
          }
          
          .card-brief {
            font-size: 12px;
            color: #909399;
            line-height: 1.4;
            margin-bottom: 8px;
          }
          
          .card-info {
            display: flex;
            gap: 12px;
            color: #909399;
            font-size: 12px;
            
            .info-item {
              display: flex;
              align-items: center;
              gap: 4px;
            }
          }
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
