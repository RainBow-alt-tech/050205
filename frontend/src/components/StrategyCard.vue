<template>
  <el-card class="strategy-card" :body-style="{ padding: 0 }" shadow="hover">
    <div class="card-image" @click="goToDetail">
      <img 
        :src="strategy.cover_image || defaultCover" 
        :alt="strategy.title"
        @error="handleImageError"
      />
      <div class="card-overlay">
        <span class="view-count"><el-icon><View /></el-icon> {{ strategy.view_count || 0 }}</span>
      </div>
    </div>
    <div class="card-content">
      <h3 class="card-title ellipsis" @click="goToDetail">{{ strategy.title }}</h3>
      <p class="card-brief line-clamp-2" v-if="strategy.brief">{{ strategy.brief }}</p>
      <div class="card-info">
        <div class="info-item">
          <el-icon size="14"><View /></el-icon>
          <span>{{ strategy.view_count || 0 }}</span>
        </div>
        <div class="info-item">
          <el-icon size="14"><Like /></el-icon>
          <span>{{ strategy.like_count || 0 }}</span>
        </div>
        <div class="info-item">
          <el-icon size="14"><ChatDotRound /></el-icon>
          <span>{{ strategy.comment_count || 0 }}</span>
        </div>
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const props = defineProps({
  strategy: {
    type: Object,
    required: true
  }
})

const defaultCover = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=beautiful%20travel%20scenery%20landscape%20photo&image_size=landscape_4_3'

function handleImageError(e) {
  e.target.src = defaultCover
}

function goToDetail() {
  router.push(`/strategies/${props.strategy.id}`)
}
</script>

<style scoped lang="scss">
.strategy-card {
  cursor: pointer;
  transition: transform 0.3s;
  
  &:hover {
    transform: translateY(-4px);
  }
  
  .card-image {
    position: relative;
    height: 180px;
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
      
      .view-count {
        background: rgba(0, 0, 0, 0.5);
        color: #fff;
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 12px;
        display: flex;
        align-items: center;
        gap: 4px;
      }
    }
  }
  
  .card-content {
    padding: 16px;
    
    .card-title {
      font-size: 16px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 8px;
      
      &:hover {
        color: #409eff;
      }
    }
    
    .card-brief {
      font-size: 14px;
      color: #909399;
      line-height: 1.5;
      margin-bottom: 12px;
    }
    
    .card-info {
      display: flex;
      gap: 16px;
      color: #909399;
      font-size: 13px;
      
      .info-item {
        display: flex;
        align-items: center;
        gap: 4px;
      }
    }
  }
}
</style>
