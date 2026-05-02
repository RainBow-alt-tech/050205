<template>
  <el-card class="destination-card" :body-style="{ padding: 0 }" shadow="hover">
    <div class="card-image" @click="goToDetail">
      <img 
        :src="destination.cover_image || defaultCover" 
        :alt="destination.name"
        @error="handleImageError"
      />
      <div class="card-overlay">
        <span class="rating" v-if="destination.rating">
          <el-icon color="#f59e0b"><Star /></el-icon>
          {{ destination.rating }}
        </span>
        <span class="recommended" v-if="destination.is_recommended">
          推荐
        </span>
      </div>
    </div>
    <div class="card-content">
      <h3 class="card-title" @click="goToDetail">
        {{ destination.name }}
        <span v-if="destination.name_en" class="name-en">{{ destination.name_en }}</span>
      </h3>
      <p class="card-location" v-if="destination.city || destination.province">
        <el-icon><Location /></el-icon>
        {{ [destination.city, destination.province, destination.country].filter(Boolean).join(' / ') }}
      </p>
      <div class="card-tags" v-if="destination.tags">
        <el-tag v-for="(tag, index) in tagsArray" :key="index" size="small" type="info" effect="plain">
          {{ tag }}
        </el-tag>
      </div>
      <div class="card-info">
        <span v-if="destination.suggested_days" class="info-item">
          建议 {{ destination.suggested_days }} 天
        </span>
        <span v-if="destination.average_budget" class="info-item">
          预算 ¥{{ destination.average_budget }}
        </span>
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const props = defineProps({
  destination: {
    type: Object,
    required: true
  }
})

const defaultCover = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=beautiful%20travel%20destination%20landmark&image_size=landscape_4_3'

const tagsArray = computed(() => {
  if (!props.destination.tags) return []
  if (typeof props.destination.tags === 'string') {
    return props.destination.tags.split(',').filter(t => t.trim())
  }
  return props.destination.tags
})

function handleImageError(e) {
  e.target.src = defaultCover
}

function goToDetail() {
  router.push(`/destinations/${props.destination.id}`)
}
</script>

<style scoped lang="scss">
.destination-card {
  cursor: pointer;
  transition: transform 0.3s;
  
  &:hover {
    transform: translateY(-4px);
  }
  
  .card-image {
    position: relative;
    height: 160px;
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
    
    .card-overlay {
      position: absolute;
      top: 10px;
      right: 10px;
      display: flex;
      gap: 8px;
      
      .rating {
        background: rgba(0, 0, 0, 0.5);
        color: #fff;
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 12px;
        display: flex;
        align-items: center;
        gap: 4px;
      }
      
      .recommended {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: #fff;
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 12px;
      }
    }
  }
  
  .card-content {
    padding: 16px;
    
    .card-title {
      font-size: 18px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 8px;
      
      &:hover {
        color: #409eff;
      }
      
      .name-en {
        font-size: 12px;
        color: #909399;
        font-weight: 400;
        margin-left: 8px;
      }
    }
    
    .card-location {
      display: flex;
      align-items: center;
      gap: 4px;
      font-size: 14px;
      color: #606266;
      margin-bottom: 10px;
    }
    
    .card-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 10px;
    }
    
    .card-info {
      display: flex;
      gap: 16px;
      color: #909399;
      font-size: 13px;
      
      .info-item {
        display: flex;
        align-items: center;
      }
    }
  }
}
</style>
