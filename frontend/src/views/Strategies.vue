<template>
  <MainLayout>
    <div class="strategies-page container">
      <div class="page-header">
        <h1 class="page-title">攻略列表</h1>
        <p class="page-subtitle">探索精彩旅行攻略，分享您的经历</p>
      </div>
      
      <div class="search-filter">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索攻略..."
          :prefix-icon="Search"
          clearable
          @clear="fetchStrategies"
          @keyup.enter="fetchStrategies"
          style="width: 300px"
        >
          <template #append>
            <el-button @click="fetchStrategies" :icon="Search" />
          </template>
        </el-input>
      </div>
      
      <div class="strategies-grid" v-loading="loading">
        <StrategyCard
          v-for="strategy in strategies"
          :key="strategy.id"
          :strategy="strategy"
        />
      </div>
      
      <el-empty v-if="!loading && strategies.length === 0" description="暂无攻略数据" />
      
      <el-pagination
        v-if="!loading && total > 0"
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[12, 24, 36]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchStrategies"
        @current-change="fetchStrategies"
        class="pagination"
      />
    </div>
  </MainLayout>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import MainLayout from '@/components/MainLayout.vue'
import StrategyCard from '@/components/StrategyCard.vue'
import { getStrategies } from '@/api/strategy'

const route = useRoute()
const loading = ref(false)
const searchKeyword = ref(route.query.keyword || '')
const currentPage = ref(1)
const pageSize = ref(12)
const total = ref(0)
const strategies = ref([])

async function fetchStrategies() {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    
    if (searchKeyword.value.trim()) {
      params.keyword = searchKeyword.value.trim()
    }
    
    const response = await getStrategies(params)
    strategies.value = response.data?.items || []
    total.value = response.data?.total || 0
  } catch (error) {
    console.error('获取攻略数据失败:', error)
  } finally {
    loading.value = false
  }
}

watch(() => route.query.keyword, (newKeyword) => {
  searchKeyword.value = newKeyword || ''
  currentPage.value = 1
  fetchStrategies()
})

onMounted(() => {
  fetchStrategies()
})
</script>

<style scoped lang="scss">
.strategies-page {
  padding: 20px 0;
  
  .page-header {
    text-align: center;
    margin-bottom: 40px;
    
    .page-title {
      font-size: 32px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 10px;
    }
    
    .page-subtitle {
      color: #909399;
      font-size: 16px;
    }
  }
  
  .search-filter {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 20px;
    margin-bottom: 30px;
    padding: 20px;
    background: #fff;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  }
  
  .strategies-grid {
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
  
  .pagination {
    margin-top: 40px;
    justify-content: center;
  }
}
</style>
