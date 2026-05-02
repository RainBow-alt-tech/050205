<template>
  <MainLayout>
    <div class="create-strategy-page container">
      <div class="page-header">
        <h1 class="page-title">{{ isEdit ? '编辑攻略' : '发布新攻略' }}</h1>
      </div>
      
      <el-form
        ref="formRef"
        :model="formData"
        :rules="rules"
        label-width="100px"
        class="strategy-form"
      >
        <el-card class="form-card">
          <template #header>
            <span class="card-title">基本信息</span>
          </template>
          
          <el-form-item label="攻略标题" prop="title">
            <el-input
              v-model="formData.title"
              placeholder="请输入攻略标题"
              maxlength="200"
              show-word-limit
            />
          </el-form-item>
          
          <el-form-item label="简短描述" prop="brief">
            <el-input
              v-model="formData.brief"
              type="textarea"
              :rows="2"
              placeholder="请输入简短描述（将显示在列表页）"
              maxlength="500"
              show-word-limit
            />
          </el-form-item>
          
          <el-form-item label="目的地" prop="destination_id">
            <el-select
              v-model="formData.destination_id"
              placeholder="请选择目的地"
              filterable
              remote
              :remote-method="searchDestinations"
              :loading="destinationLoading"
              style="width: 300px"
              clearable
            >
              <el-option
                v-for="dest in destinationOptions"
                :key="dest.id"
                :label="dest.name"
                :value="dest.id"
              />
            </el-select>
          </el-form-item>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="出行天数" prop="days">
                <el-input-number
                  v-model="formData.days"
                  :min="1"
                  :max="30"
                  placeholder="请输入出行天数"
                  style="width: 200px"
                />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="预算（元）" prop="budget">
                <el-input-number
                  v-model="formData.budget"
                  :min="0"
                  placeholder="请输入预算"
                  style="width: 200px"
                />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="出行类型" prop="travel_type">
                <el-select
                  v-model="formData.travel_type"
                  placeholder="请选择出行类型"
                  style="width: 200px"
                  clearable
                >
                  <el-option label="自由行" value="自由行" />
                  <el-option label="跟团游" value="跟团游" />
                  <el-option label="自驾游" value="自驾游" />
                  <el-option label="亲子游" value="亲子游" />
                  <el-option label="情侣游" value="情侣游" />
                  <el-option label="商务游" value="商务游" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="难度" prop="difficulty">
                <el-rate
                  v-model="formData.difficulty"
                  :max="5"
                  show-text
                  :texts="['简单', '一般', '中等', '较难', '困难']"
                />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-form-item label="标签" prop="tags">
            <el-select
              v-model="formData.tags"
              multiple
              filterable
              allow-create
              default-first-option
              placeholder="请选择或输入标签"
              style="width: 100%"
            >
              <el-option label="自然风光" value="自然风光" />
              <el-option label="历史文化" value="历史文化" />
              <el-option label="美食探店" value="美食探店" />
              <el-option label="购物血拼" value="购物血拼" />
              <el-option label="亲子互动" value="亲子互动" />
              <el-option label="情侣浪漫" value="情侣浪漫" />
              <el-option label="户外探险" value="户外探险" />
              <el-option label="摄影打卡" value="摄影打卡" />
            </el-select>
          </el-form-item>
          
          <el-form-item label="封面图片" prop="cover_image">
            <div class="upload-area">
              <el-upload
                :action="uploadUrl"
                :headers="uploadHeaders"
                :on-success="handleUploadSuccess"
                :on-error="handleUploadError"
                list-type="picture-card"
                :limit="1"
                accept="image/*"
              >
                <template v-if="!formData.cover_image">
                  <el-icon class="avatar-uploader-icon"><Plus /></el-icon>
                  <div class="el-upload__text">上传封面</div>
                </template>
                <template v-else>
                  <img :src="formData.cover_image" style="width: 100%; height: 100%; object-fit: cover" />
                </template>
              </el-upload>
              <div class="upload-tip">支持 JPG、PNG 格式，建议尺寸 800x600</div>
            </div>
          </el-form-item>
        </el-card>
        
        <el-card class="form-card">
          <template #header>
            <span class="card-title">攻略内容</span>
          </template>
          
          <el-form-item prop="content">
            <el-input
              v-model="formData.content"
              type="textarea"
              :rows="20"
              placeholder="请输入攻略内容，支持 HTML 格式"
            />
            <div class="editor-tip">
              提示：您可以使用 HTML 标签来排版内容，例如 &lt;h1&gt;标题&lt;/h1&gt;、&lt;img src="图片地址" /&gt;、&lt;p&gt;段落&lt;/p&gt;
            </div>
          </el-form-item>
        </el-card>
        
        <el-card class="form-card">
          <template #header>
            <span class="card-title">发布设置</span>
          </template>
          
          <el-form-item label="是否公开">
            <el-switch
              v-model="formData.is_public"
              active-text="是"
              inactive-text="否"
            />
          </el-form-item>
        </el-card>
        
        <el-form-item class="form-actions">
          <el-button type="primary" size="large" :loading="submitting" @click="handleSubmit">
            {{ isEdit ? '保存修改' : '发布攻略' }}
          </el-button>
          <el-button size="large" @click="handleDraft">
            保存草稿
          </el-button>
          <el-button size="large" @click="$router.back()">
            取消
          </el-button>
        </el-form-item>
      </el-form>
    </div>
  </MainLayout>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import MainLayout from '@/components/MainLayout.vue'
import { searchDestinations as searchDest } from '@/api/destination'
import { createStrategy, updateStrategy, getStrategy } from '@/api/strategy'

const route = useRoute()
const router = useRouter()

const formRef = ref(null)
const submitting = ref(false)
const destinationLoading = ref(false)
const destinationOptions = ref([])

const isEdit = computed(() => !!route.params.id)

const formData = reactive({
  title: '',
  brief: '',
  content: '',
  cover_image: '',
  destination_id: null,
  days: null,
  budget: null,
  travel_type: '',
  difficulty: 1,
  tags: [],
  is_public: true
})

const rules = {
  title: [
    { required: true, message: '请输入攻略标题', trigger: 'blur' },
    { min: 5, max: 200, message: '标题长度应为5-200个字符', trigger: 'blur' }
  ],
  brief: [
    { max: 500, message: '描述不能超过500个字符', trigger: 'blur' }
  ],
  content: [
    { required: true, message: '请输入攻略内容', trigger: 'blur' }
  ]
}

const uploadUrl = computed(() => '/api/strategies/upload-image')
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token')}`
}))

async function searchDestinations(keyword) {
  if (keyword) {
    destinationLoading.value = true
    try {
      const response = await searchDest(keyword)
      destinationOptions.value = response.data?.items || []
    } catch (error) {
      console.error('搜索目的地失败:', error)
    } finally {
      destinationLoading.value = false
    }
  } else {
    destinationOptions.value = []
  }
}

function handleUploadSuccess(response) {
  if (response.data?.url) {
    formData.cover_image = response.data.url
    ElMessage.success('封面上传成功')
  }
}

function handleUploadError() {
  ElMessage.error('封面上传失败')
}

async function loadStrategy() {
  if (!route.params.id) return
  
  try {
    const response = await getStrategy(route.params.id)
    const data = response.data
    
    Object.assign(formData, {
      title: data.title || '',
      brief: data.brief || '',
      content: data.content || '',
      cover_image: data.cover_image || '',
      destination_id: data.destination_id || null,
      days: data.days || null,
      budget: data.budget || null,
      travel_type: data.travel_type || '',
      difficulty: data.difficulty || 1,
      tags: data.tags ? (typeof data.tags === 'string' ? data.tags.split(',').filter(t => t.trim()) : data.tags) : [],
      is_public: data.is_public !== false
    })
    
    if (data.destination_id) {
      destinationOptions.value = [{ id: data.destination_id, name: data.destination?.name || '已选择' }]
    }
  } catch (error) {
    console.error('加载攻略失败:', error)
  }
}

async function handleSubmit() {
  if (!formRef.value) return
  
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitting.value = true
  
  try {
    const submitData = {
      ...formData,
      tags: formData.tags.join(',')
    }
    
    if (isEdit.value) {
      await updateStrategy(route.params.id, submitData)
      ElMessage.success('攻略更新成功')
    } else {
      await createStrategy(submitData)
      ElMessage.success('攻略发布成功')
    }
    
    router.push('/user/my-strategies')
  } catch (error) {
    console.error('提交失败:', error)
  } finally {
    submitting.value = false
  }
}

function handleDraft() {
  ElMessage.info('草稿保存功能开发中')
}

onMounted(() => {
  if (isEdit.value) {
    loadStrategy()
  }
})
</script>

<style scoped lang="scss">
.create-strategy-page {
  padding: 20px 0;
  max-width: 900px;
  margin: 0 auto;
  
  .page-header {
    margin-bottom: 20px;
    
    .page-title {
      font-size: 24px;
      font-weight: 600;
      color: #303133;
      margin: 0;
    }
  }
  
  .strategy-form {
    .form-card {
      margin-bottom: 20px;
      
      .card-title {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
      }
    }
    
    .upload-area {
      .avatar-uploader-icon {
        font-size: 28px;
        color: #8c939d;
      }
      
      .el-upload__text {
        margin-top: 8px;
        color: #8c939d;
      }
      
      .upload-tip {
        margin-top: 10px;
        font-size: 12px;
        color: #909399;
      }
    }
    
    .editor-tip {
      margin-top: 10px;
      font-size: 12px;
      color: #909399;
      background: #f5f7fa;
      padding: 10px;
      border-radius: 4px;
    }
    
    .form-actions {
      text-align: center;
      padding-top: 20px;
    }
  }
}
</style>
