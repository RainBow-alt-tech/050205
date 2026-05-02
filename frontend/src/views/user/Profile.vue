<template>
  <el-card class="profile-card">
    <template #header>
      <span class="card-title">个人资料</span>
    </template>
    
    <el-form
      ref="formRef"
      :model="formData"
      :rules="rules"
      label-width="100px"
      class="profile-form"
    >
      <el-form-item label="头像">
        <el-upload
          class="avatar-uploader"
          :action="uploadUrl"
          :headers="uploadHeaders"
          :show-file-list="false"
          :on-success="handleAvatarSuccess"
          accept="image/*"
        >
          <el-avatar :size="100" class="upload-avatar">
            <template v-if="formData.avatar">
              <img :src="formData.avatar" />
            </template>
            <template v-else>
              <el-icon class="avatar-icon"><Plus /></el-icon>
            </template>
          </el-avatar>
        </el-upload>
        <div class="upload-tip">支持 JPG、PNG 格式，建议尺寸 200x200</div>
      </el-form-item>
      
      <el-form-item label="用户名">
        <el-input v-model="formData.username" disabled />
      </el-form-item>
      
      <el-form-item label="邮箱">
        <el-input v-model="formData.email" disabled />
      </el-form-item>
      
      <el-form-item label="昵称" prop="nickname">
        <el-input
          v-model="formData.nickname"
          placeholder="请输入昵称"
          maxlength="50"
          show-word-limit
        />
      </el-form-item>
      
      <el-form-item label="手机号" prop="phone">
        <el-input
          v-model="formData.phone"
          placeholder="请输入手机号"
          maxlength="20"
        />
      </el-form-item>
      
      <el-form-item label="个人简介" prop="bio">
        <el-input
          v-model="formData.bio"
          type="textarea"
          :rows="3"
          placeholder="介绍一下自己吧..."
          maxlength="500"
          show-word-limit
        />
      </el-form-item>
      
      <el-form-item>
        <el-button type="primary" :loading="saving" @click="handleSave">
          保存修改
        </el-button>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/store/user'
import { updateUserProfile } from '@/api/user'

const formRef = ref(null)
const saving = ref(false)
const userStore = useUserStore()

const formData = reactive({
  username: '',
  email: '',
  nickname: '',
  phone: '',
  bio: '',
  avatar: ''
})

const rules = {
  nickname: [
    { max: 50, message: '昵称不能超过50个字符', trigger: 'blur' }
  ],
  phone: [
    { max: 20, message: '手机号不能超过20个字符', trigger: 'blur' }
  ],
  bio: [
    { max: 500, message: '个人简介不能超过500个字符', trigger: 'blur' }
  ]
}

const uploadUrl = computed(() => '/api/strategies/upload-image')
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token')}`
}))

function handleAvatarSuccess(response) {
  if (response.data?.url) {
    formData.avatar = response.data.url
    ElMessage.success('头像上传成功')
  }
}

async function handleSave() {
  if (!formRef.value) return
  
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  saving.value = true
  
  try {
    const updateData = {}
    if (formData.nickname !== userStore.user?.nickname) {
      updateData.nickname = formData.nickname
    }
    if (formData.phone !== userStore.user?.phone) {
      updateData.phone = formData.phone
    }
    if (formData.bio !== userStore.user?.bio) {
      updateData.bio = formData.bio
    }
    if (formData.avatar !== userStore.user?.avatar) {
      updateData.avatar = formData.avatar
    }
    
    if (Object.keys(updateData).length === 0) {
      ElMessage.info('没有修改内容')
      saving.value = false
      return
    }
    
    await updateUserProfile(updateData)
    userStore.updateUser(updateData)
    ElMessage.success('保存成功')
  } catch (error) {
    console.error('保存失败:', error)
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  if (userStore.user) {
    formData.username = userStore.user.username || ''
    formData.email = userStore.user.email || ''
    formData.nickname = userStore.user.nickname || ''
    formData.phone = userStore.user.phone || ''
    formData.bio = userStore.user.bio || ''
    formData.avatar = userStore.user.avatar || ''
  }
})
</script>

<style scoped lang="scss">
.profile-card {
  .card-title {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
  }
  
  .profile-form {
    max-width: 500px;
    
    .avatar-uploader {
      .upload-avatar {
        background: #f5f7fa;
        cursor: pointer;
        
        .avatar-icon {
          font-size: 28px;
          color: #8c939d;
        }
      }
    }
    
    .upload-tip {
      margin-top: 10px;
      font-size: 12px;
      color: #909399;
    }
  }
}
</style>
