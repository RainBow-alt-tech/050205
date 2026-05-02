<template>
  <MainLayout>
    <div class="travel-tools-page container">
      <div class="page-header">
        <h1 class="page-title">出行工具</h1>
        <p class="page-subtitle">行程规划、预算计算，让旅行更轻松</p>
      </div>
      
      <el-tabs v-model="activeTab" class="tools-tabs">
        <el-tab-pane label="行程规划" name="plan">
          <div class="tab-content">
            <div class="tools-grid">
              <div class="tool-section">
                <el-card shadow="hover" class="tool-card cursor-pointer" @click="handleNewPlan">
                  <el-icon size="48" color="#409eff"><EditPen /></el-icon>
                  <h3>新建行程</h3>
                  <p>创建新的旅行计划，规划您的完美旅程</p>
                </el-card>
              </div>
              
              <div class="tool-section">
                <h3 class="section-title">我的行程</h3>
                <div v-if="travelPlans.length > 0" class="plans-list">
                  <div v-for="plan in travelPlans" :key="plan.id" class="plan-item">
                    <div class="plan-info">
                      <h4 class="plan-title">{{ plan.title }}</h4>
                      <div class="plan-meta">
                        <span v-if="plan.destination">
                          <el-icon><Location /></el-icon>
                          {{ plan.destination }}
                        </span>
                        <span v-if="plan.start_date && plan.end_date">
                          <el-icon><Calendar /></el-icon>
                          {{ formatDate(plan.start_date) }} - {{ formatDate(plan.end_date) }}
                        </span>
                        <span v-if="plan.total_budget">
                          <el-icon><Money /></el-icon>
                          ¥{{ plan.total_budget }}
                        </span>
                      </div>
                    </div>
                    <div class="plan-actions">
                      <el-button type="primary" size="small" link>编辑</el-button>
                      <el-button size="small" link type="danger">删除</el-button>
                    </div>
                  </div>
                </div>
                <el-empty v-else description="暂无行程计划，快来创建一个吧" />
              </div>
            </div>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="预算计算" name="budget">
          <div class="tab-content">
            <div class="budget-calculator">
              <el-card class="calculator-card">
                <h3 class="section-title">快速预算计算</h3>
                <el-form :model="budgetForm" label-width="120px">
                  <el-form-item label="出行天数">
                    <el-input-number v-model="budgetForm.days" :min="1" :max="30" />
                  </el-form-item>
                  <el-form-item label="出行人数">
                    <el-input-number v-model="budgetForm.people" :min="1" :max="20" />
                  </el-form-item>
                  <el-form-item label="住宿标准">
                    <el-select v-model="budgetForm.accommodation" style="width: 200px">
                      <el-option label="经济型" value="economy" />
                      <el-option label="舒适型" value="comfort" />
                      <el-option label="豪华型" value="luxury" />
                    </el-select>
                  </el-form-item>
                  <el-form-item label="餐饮标准">
                    <el-select v-model="budgetForm.food" style="width: 200px">
                      <el-option label="经济型" value="economy" />
                      <el-option label="舒适型" value="comfort" />
                      <el-option label="豪华型" value="luxury" />
                    </el-select>
                  </el-form-item>
                  <el-form-item label="交通方式">
                    <el-select v-model="budgetForm.transport" style="width: 200px">
                      <el-option label="经济型" value="economy" />
                      <el-option label="舒适型" value="comfort" />
                      <el-option label="豪华型" value="luxury" />
                    </el-select>
                  </el-form-item>
                  <el-form-item>
                    <el-button type="primary" @click="calculateBudget">计算预算</el-button>
                  </el-form-item>
                </el-form>
                
                <div v-if="budgetResult" class="budget-result">
                  <h4>预估总预算</h4>
                  <div class="result-total">¥{{ budgetResult.total }}</div>
                  <div class="result-breakdown">
                    <div class="result-item">
                      <span>住宿</span>
                      <span class="amount">¥{{ budgetResult.accommodation }}</span>
                    </div>
                    <div class="result-item">
                      <span>餐饮</span>
                      <span class="amount">¥{{ budgetResult.food }}</span>
                    </div>
                    <div class="result-item">
                      <span>交通</span>
                      <span class="amount">¥{{ budgetResult.transport }}</span>
                    </div>
                    <div class="result-item">
                      <span>景点/娱乐</span>
                      <span class="amount">¥{{ budgetResult.activities }}</span>
                    </div>
                    <div class="result-item">
                      <span>其他</span>
                      <span class="amount">¥{{ budgetResult.other }}</span>
                    </div>
                  </div>
                </div>
              </el-card>
            </div>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="实用工具" name="utils">
          <div class="tab-content">
            <div class="utils-grid">
              <el-card shadow="hover" class="utils-card">
                <el-icon size="40" color="#67c23a"><Sunny /></el-icon>
                <h3>天气预报</h3>
                <p>查询目的地实时天气信息</p>
                <el-button type="primary" link>即将上线</el-button>
              </el-card>
              
              <el-card shadow="hover" class="utils-card">
                <el-icon size="40" color="#409eff"><MapLocation /></el-icon>
                <h3>路线规划</h3>
                <p>智能规划最优出行路线</p>
                <el-button type="primary" link>即将上线</el-button>
              </el-card>
              
              <el-card shadow="hover" class="utils-card">
                <el-icon size="40" color="#e6a23c"><Currency /></el-icon>
                <h3>汇率换算</h3>
                <p>实时汇率查询与换算</p>
                <el-button type="primary" link>即将上线</el-button>
              </el-card>
              
              <el-card shadow="hover" class="utils-card">
                <el-icon size="40" color="#f56c6c"><Service /></el-icon>
                <h3>紧急联系</h3>
                <p>常用紧急联系方式查询</p>
                <el-button type="primary" link>即将上线</el-button>
              </el-card>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
  </MainLayout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import MainLayout from '@/components/MainLayout.vue'
import { getTravelPlans } from '@/api/travelTool'
import dayjs from 'dayjs'

const router = useRouter()

const activeTab = ref('plan')
const travelPlans = ref([])

const budgetForm = reactive({
  days: 5,
  people: 2,
  accommodation: 'comfort',
  food: 'comfort',
  transport: 'economy'
})

const budgetResult = ref(null)

const budgetStandards = {
  accommodation: { economy: 200, comfort: 400, luxury: 800 },
  food: { economy: 100, comfort: 200, luxury: 400 },
  transport: { economy: 50, comfort: 150, luxury: 300 }
}

function formatDate(date) {
  if (!date) return ''
  return dayjs(date).format('MM-DD')
}

function handleNewPlan() {
  router.push('/strategy/create')
}

function calculateBudget() {
  const { days, people, accommodation, food, transport } = budgetForm
  
  const accommodationCost = budgetStandards.accommodation[accommodation] * days * Math.ceil(people / 2)
  const foodCost = budgetStandards.food[food] * days * people
  const transportCost = budgetStandards.transport[transport] * days * people
  const activitiesCost = 300 * days * people
  const otherCost = (accommodationCost + foodCost + transportCost + activitiesCost) * 0.1
  
  const total = accommodationCost + foodCost + transportCost + activitiesCost + otherCost
  
  budgetResult.value = {
    total: Math.round(total),
    accommodation: Math.round(accommodationCost),
    food: Math.round(foodCost),
    transport: Math.round(transportCost),
    activities: Math.round(activitiesCost),
    other: Math.round(otherCost)
  }
}

async function fetchTravelPlans() {
  try {
    const response = await getTravelPlans({ page: 1, page_size: 10 })
    travelPlans.value = response.data?.items || []
  } catch (error) {
    console.error('获取行程计划失败:', error)
  }
}

onMounted(() => {
  fetchTravelPlans()
})
</script>

<style scoped lang="scss">
.travel-tools-page {
  padding: 20px 0;
  
  .page-header {
    text-align: center;
    margin-bottom: 30px;
    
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
  
  .tools-tabs {
    background: #fff;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
    
    .tab-content {
      padding: 20px 0;
    }
  }
  
  .tools-grid {
    display: grid;
    grid-template-columns: 300px 1fr;
    gap: 30px;
    
    @media (max-width: 992px) {
      grid-template-columns: 1fr;
    }
    
    .tool-section {
      .tool-card {
        text-align: center;
        padding: 40px 20px;
        height: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        
        h3 {
          font-size: 18px;
          font-weight: 600;
          color: #303133;
          margin: 20px 0 10px;
        }
        
        p {
          color: #909399;
          font-size: 14px;
          line-height: 1.5;
        }
      }
      
      .section-title {
        font-size: 18px;
        font-weight: 600;
        color: #303133;
        margin-bottom: 20px;
      }
      
      .plans-list {
        display: flex;
        flex-direction: column;
        gap: 15px;
        
        .plan-item {
          background: #f5f7fa;
          border-radius: 8px;
          padding: 20px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          
          .plan-info {
            .plan-title {
              font-size: 16px;
              font-weight: 500;
              color: #303133;
              margin: 0 0 8px;
            }
            
            .plan-meta {
              display: flex;
              flex-wrap: wrap;
              gap: 15px;
              color: #909399;
              font-size: 13px;
              
              span {
                display: flex;
                align-items: center;
                gap: 4px;
              }
            }
          }
          
          .plan-actions {
            flex-shrink: 0;
          }
        }
      }
    }
  }
  
  .budget-calculator {
    max-width: 600px;
    margin: 0 auto;
    
    .calculator-card {
      .section-title {
        font-size: 18px;
        font-weight: 600;
        color: #303133;
        margin-bottom: 20px;
      }
    }
    
    .budget-result {
      margin-top: 30px;
      padding-top: 30px;
      border-top: 1px solid #ebeef5;
      
      h4 {
        font-size: 16px;
        font-weight: 500;
        color: #303133;
        margin-bottom: 15px;
      }
      
      .result-total {
        font-size: 36px;
        font-weight: 700;
        color: #409eff;
        margin-bottom: 20px;
        text-align: center;
      }
      
      .result-breakdown {
        display: flex;
        flex-direction: column;
        gap: 12px;
        
        .result-item {
          display: flex;
          justify-content: space-between;
          padding: 10px 0;
          border-bottom: 1px solid #f0f2f5;
          
          .amount {
            font-weight: 500;
            color: #303133;
          }
        }
      }
    }
  }
  
  .utils-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px;
    
    @media (max-width: 1200px) {
      grid-template-columns: repeat(2, 1fr);
    }
    
    @media (max-width: 576px) {
      grid-template-columns: 1fr;
    }
    
    .utils-card {
      text-align: center;
      padding: 30px 20px;
      
      h3 {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
        margin: 15px 0 10px;
      }
      
      p {
        color: #909399;
        font-size: 13px;
        margin-bottom: 15px;
      }
    }
  }
}
</style>
