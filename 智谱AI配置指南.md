# 智谱 AI 配置指南

## 📋 配置步骤

### 1. 获取 API Key

1. 访问 [智谱开放平台](https://open.bigmodel.cn/)
2. 注册/登录账号
3. 进入「API Keys」页面
4. 点击「创建新的 API Key」
5. 复制生成的 API Key（格式类似：`xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx.xxxxxxxx`）

### 2. 在厨房助手中配置

1. 打开 `index.html`
2. 点击右上角的 ⚙️ 设置按钮
3. 按以下方式填写：

```
API Keys（每行一个）：
粘贴你的智谱 API Key

接口类型：
选择「OpenAI 兼容（智谱 / z.ai / 国内代理）」

模型名称：
glm-4-flash（免费，推荐）
或
glm-4（付费，更强大）
```

4. 点击「💾 保存」

### 3. 测试配置

#### 方法一：使用测试工具
1. 打开 `test-zhipu.html`
2. 输入你的 API Key
3. 点击「🚀 测试接口」
4. 查看测试结果

#### 方法二：在厨房助手中测试
1. 打开任意菜谱详情页
2. 点击「🔄 替代食材」或其他 AI 功能
3. 查看是否正常返回结果

## 🔧 技术细节

### 智谱 AI 接口配置

```javascript
接口地址：https://open.bigmodel.cn/api/paas/v4/chat/completions
请求方法：POST
请求头：
  Content-Type: application/json
  Authorization: Bearer YOUR_API_KEY

请求体：
{
  "model": "glm-4-flash",
  "messages": [
    {"role": "user", "content": "你的提示词"}
  ],
  "max_tokens": 500,
  "stream": false
}
```

### 支持的模型

| 模型名称 | 说明 | 价格 |
|---------|------|------|
| `glm-4-flash` | 快速响应，适合日常使用 | 免费 |
| `glm-4` | 更强大的推理能力 | 付费 |
| `glm-4-plus` | 最强版本 | 付费 |

## ❓ 常见问题

### Q1: 提示「Key 无效」
**原因：**
- API Key 输入错误
- API Key 已过期
- 账号余额不足

**解决方法：**
1. 检查 API Key 是否完整复制
2. 登录智谱平台查看 Key 状态
3. 检查账号余额

### Q2: 提示「HTTP 429」或「Key 限额」
**原因：**
- 超过免费配额
- 请求频率过高

**解决方法：**
1. 等待配额重置（通常每天重置）
2. 升级到付费版本
3. 减少请求频率

### Q3: 提示「网络错误」
**原因：**
- 网络连接问题
- 防火墙拦截
- DNS 解析失败

**解决方法：**
1. 检查网络连接
2. 尝试使用 VPN
3. 检查防火墙设置

### Q4: 返回内容为空
**原因：**
- 模型名称错误
- 请求参数不正确

**解决方法：**
1. 确认模型名称为 `glm-4-flash` 或 `glm-4`
2. 使用 `test-zhipu.html` 测试接口
3. 查看浏览器控制台错误信息（按 F12）

## 🎯 最佳实践

1. **使用免费模型**：对于菜谱助手，`glm-4-flash` 完全够用
2. **保护 API Key**：不要将 API Key 分享给他人
3. **监控用量**：定期查看 API 使用情况
4. **备用方案**：可以配置多个 API Key 轮换使用

## 📞 获取帮助

- 智谱 AI 官方文档：https://open.bigmodel.cn/dev/api
- 智谱 AI 社区：https://open.bigmodel.cn/forum
- 本项目问题反馈：在浏览器按 F12 查看控制台错误信息

## 🔄 更新日志

- 2024-02-23: 修复智谱 AI 接口兼容性问题
- 2024-02-23: 添加详细配置说明和测试工具
