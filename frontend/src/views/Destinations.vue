<template>
  <MainLayout>
    <div class="destinations-page container">
      <div class="page-header">
        <h1 class="page-title">目的地指南</h1>
        <p class="page-subtitle">发现全球热门旅游目的地</p>
      </div>
      
      <div class="search-filter">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索目的地..."
          :prefix-icon="Search"
          clearable
          @clear="fetchDestinations"
          @keyup.enter="fetchDestinations"
          style="width: 300px"
        >
          <template #append>
            <el-button @click="fetchDestinations" :icon="Search" />
          </template>
        </el-input>
        
        <div class="filter-tags">
          <el-tag
            v-for="category in categories"
            :key="category.value"
            :type="filters.category === category.value ? 'primary' : 'info'"
            effect="plain"
            class="filter-tag cursor-pointer"
            @click="selectCategory(category.value)"
          >
            {{ category.label }}
          </el-tag>
        </div>
      </div>
      
      <div class="destinations-grid" v-loading="loading">
        <DestinationCard
          v-for="dest in destinations"
          :key="dest.id"
          :destination="dest"
        />
      </div>
      
      <el-empty v-if="!loading && destinations.length === 0" description="暂无目的地数据" />
      
      <el-pagination
        v-if="!loading && total > 0"
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[12, 24, 36]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchDestinations"
        @current-change="fetchDestinations"
        class="pagination"
      />
    </div>
  </MainLayout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import MainLayout from '@/components/MainLayout.vue'
import DestinationCard from '@/components/DestinationCard.vue'
import { getDestinations } from '@/api/destination'

const loading = ref(false)
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(12)
const total = ref(0)
const destinations = ref([])

const categories = [
  { label: '全部', value: '' },
  { label: '国内游', value: '国内' },
  { label: '出境游', value: '出境' },
  { label: '海岛游', value: '海岛' },
  { label: '城市游', value: '城市' },
  { label: '自然风光', value: '自然' }
]

const filters = reactive({
  category: ''
})

function selectCategory(value) {
  filters.category = value
  currentPage.value = 1
  fetchDestinations()
}

async function fetchDestinations() {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    
    if (searchKeyword.value.trim()) {
      params.keyword = searchKeyword.value.trim()
    }
    
    if (filters.category) {
      params.category = filters.category
    }
    
    const response = await getDestinations(params)
    destinations.value = response.data?.items || []
    total.value = response.data?.total || 0
  } catch (error) {
    console.error('获取目的地数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchDestinations()
})
</script>

<style scoped lang="scss">
.destinations-page {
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
    
    .filter-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    
    .filter-tag {
      padding: 6px 16px;
      border-radius: 20px;
    }
  }
  
  .destinations-grid {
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
