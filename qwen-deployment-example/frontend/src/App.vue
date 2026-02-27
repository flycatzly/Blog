<template>
  <div class="container">
    <header class="header">
      <h1>Qwen 模型对话系统</h1>
    </header>
    
    <div class="content">
      <div class="sidebar">
        <el-card class="model-selector">
          <template #header>
            <span>模型选择</span>
          </template>
          
          <el-radio-group v-model="selectedModel" @change="onModelChange" style="display: flex; flex-direction: column; gap: 10px;">
            <el-radio label="qwen-7b">Qwen-7B</el-radio>
            <el-radio label="qwen-14b">Qwen-14B</el-radio>
            <el-radio label="qwen-72b">Qwen-72B</el-radio>
            <el-radio label="qwen3.5-plus">Qwen3.5-Plus</el-radio>
            <el-radio label="deepseek-v2">DeepSeek V2</el-radio>
            <el-radio label="deepseek-v2.5">DeepSeek V2.5</el-radio>
          </el-radio-group>
          
          <div class="model-info">
            <p><strong>当前模型:</strong> {{ selectedModel }}</p>
            <p><strong>状态:</strong> 
              <el-tag :type="modelStatus === 'ready' ? 'success' : modelStatus === 'loading' ? 'warning' : 'danger'">
                {{ modelStatusText }}
              </el-tag>
            </p>
          </div>
        </el-card>
        
        <el-card class="settings-panel">
          <template #header>
            <span>参数设置</span>
          </template>
          
          <div class="setting-item">
            <label>最大 Tokens:</label>
            <el-slider v-model="maxTokens" :min="1" :max="2048" show-input></el-slider>
          </div>
          
          <div class="setting-item">
            <label>温度 (Temperature):</label>
            <el-slider v-model="temperature" :min="0.1" :max="1.0" :step="0.1" show-input></el-slider>
          </div>
        </el-card>
      </div>
      
      <div class="chat-container">
        <div class="chat-messages" ref="messagesRef">
          <div 
            v-for="(msg, index) in messages" 
            :key="index" 
            :class="['message', msg.role]"
          >
            <div class="avatar">
              <el-icon v-if="msg.role === 'user'"><User /></el-icon>
              <el-icon v-else><ChatLineRound /></el-icon>
            </div>
            <div class="content">
              <div class="role">{{ msg.role === 'user' ? '用户' : '助手' }}</div>
              <div class="text" v-html="formatMessage(msg.content)"></div>
            </div>
          </div>
          
          <div v-if="isLoading" class="message assistant">
            <div class="avatar">
              <el-icon><ChatLineRound /></el-icon>
            </div>
            <div class="content">
              <div class="role">助手</div>
              <div class="text">
                <el-skeleton :rows="2" animated />
              </div>
            </div>
          </div>
        </div>
        
        <div class="chat-input">
          <el-input
            v-model="inputMessage"
            :autosize="{ minRows: 2, maxRows: 4 }"
            type="textarea"
            placeholder="请输入您的问题..."
            :disabled="isLoading"
            @keyup.enter="sendQuestion"
          />
          <el-button 
            type="primary" 
            :loading="isLoading" 
            @click="sendQuestion"
            style="margin-top: 10px;"
          >
            发送
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import axios from 'axios'
import { User, ChatLineRound, Loading } from '@element-plus/icons-vue'

// 状态变量
const selectedModel = ref('qwen-7b')
const maxTokens = ref(512)
const temperature = ref(0.7)
const inputMessage = ref('')
const messages = ref([])
const isLoading = ref(false)
const modelStatus = ref('ready') // ready, loading, error
const messagesRef = ref(null)

// 计算属性
const modelStatusText = computed(() => {
  switch(modelStatus.value) {
    case 'ready': return '就绪'
    case 'loading': return '加载中'
    case 'error': return '错误'
    default: return '未知'
  }
})

// 格式化消息内容（支持换行）
const formatMessage = (text) => {
  return text.replace(/\n/g, '<br />')
}

// 获取支持的模型列表
const fetchModels = async () => {
  try {
    const response = await axios.get('/api/models')
    console.log('支持的模型:', response.data.models)
  } catch (error) {
    console.error('获取模型列表失败:', error)
  }
}

// 切换模型
const onModelChange = async (model) => {
  console.log(`切换到模型: ${model}`)
  // 这里可以添加模型切换的逻辑
}

// 发送问题
const sendQuestion = async () => {
  if (!inputMessage.value.trim() || isLoading.value) return
  
  // 添加用户消息到聊天记录
  const userMessage = {
    role: 'user',
    content: inputMessage.value
  }
  messages.value.push(userMessage)
  
  const question = inputMessage.value
  inputMessage.value = ''
  isLoading.value = true
  modelStatus.value = 'loading'
  
  try {
    // 调用后端API
    const response = await axios.post('/api/chat', {
      prompt: question,
      model: selectedModel.value,
      max_tokens: maxTokens.value,
      temperature: temperature.value
    })
    
    // 添加助手回复到聊天记录
    const assistantMessage = {
      role: 'assistant',
      content: response.data.response
    }
    messages.value.push(assistantMessage)
  } catch (error) {
    console.error('获取回答失败:', error)
    
    // 添加错误信息到聊天记录
    const errorMessage = {
      role: 'assistant',
      content: `错误: ${error.response?.data?.detail || error.message || '请求失败'}`
    }
    messages.value.push(errorMessage)
  } finally {
    isLoading.value = false
    modelStatus.value = 'ready'
    
    // 滚动到底部
    await nextTick()
    scrollToBottom()
  }
}

// 滚动到底部
const scrollToBottom = () => {
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  }
}

// 页面加载时获取模型列表
onMounted(async () => {
  await fetchModels()
  
  // 添加欢迎消息
  messages.value.push({
    role: 'assistant',
    content: '您好！我是通义千问AI助手，请问有什么可以帮助您的？您可以从左侧选择不同的模型进行对话。'
  })
  
  // 滚动到底部
  await nextTick()
  scrollToBottom()
})
</script>

<style scoped>
.container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background-color: #409EFF;
  color: white;
  padding: 20px;
  text-align: center;
}

.header h1 {
  margin: 0;
  font-size: 1.8em;
}

.content {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.sidebar {
  width: 300px;
  padding: 20px;
  background-color: #f5f5f5;
  border-right: 1px solid #ddd;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.model-selector .el-card__body,
.settings-panel .el-card__body {
  padding: 20px;
}

.model-info {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #eee;
}

.setting-item {
  margin-bottom: 15px;
}

.setting-item label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 20px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background-color: #fafafa;
  border-radius: 8px;
  margin-bottom: 20px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.message {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.message.user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.message .avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background-color: #409EFF;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
}

.message.user .avatar {
  background-color: #67C23A;
}

.message .content {
  max-width: 80%;
}

.message .role {
  font-weight: bold;
  margin-bottom: 5px;
  font-size: 0.9em;
}

.message.user .role {
  text-align: right;
}

.message .text {
  background-color: white;
  padding: 12px 16px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  line-height: 1.5;
}

.message.user .text {
  background-color: #ecf5ff;
}

.chat-input {
  padding: 10px;
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 -2px 10px rgba(0,0,0,0.05);
}

@media (max-width: 768px) {
  .content {
    flex-direction: column;
  }
  
  .sidebar {
    width: 100%;
    padding: 10px;
  }
  
  .chat-container {
    padding: 10px;
  }
}
</style>
</template>