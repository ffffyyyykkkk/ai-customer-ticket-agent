# AI客服工单智能体

一个基于 Python、Streamlit、SQLite、通义千问大模型和 Agent 工具调用构建的智能客服工单系统。

系统可以接收客户工单，自动分析问题类别、紧急程度和客户情绪，检索本地客服知识库，并根据客户问题自主选择订单、物流、退款或账号查询工具，最终生成客服回复建议。

---

## 项目功能

### 工单管理

- 提交客户工单
- 保存客户名称、联系电话和问题描述
- 查看全部工单
- 按状态和类别筛选工单
- 根据关键词搜索工单
- 编辑和删除工单
- 更新工单处理状态
- 填写处理人和处理备注
- 导出 CSV 工单数据

### 智能分析

- 自动判断问题类别
- 自动判断紧急程度
- 自动识别客户情绪
- 自动生成问题摘要
- 自动生成客服回复建议
- 大模型调用失败时自动切换到本地规则

### 知识库检索

系统内置本地客服知识库，目前包含：

- 账号登录与密码问题
- 重复扣款处理
- 物流长时间未更新
- 商品损坏或无法使用
- 退货退款流程
- 服务投诉处理流程

系统会根据客户问题中的关键词检索相关知识，并将标准处理方案提供给大模型参考。

### Agent 工具调用

系统可以根据工单内容自主判断是否需要调用业务工具。

目前支持：

| 工具名称 | 功能 |
|---|---|
| query_order | 查询订单状态、商品、支付状态和金额 |
| query_logistics | 查询物流公司、运输状态和最新位置 |
| query_refund | 查询退款状态、退款金额和预计到账时间 |
| query_account | 查询账号状态、锁定状态和风险等级 |

当前业务数据为模拟数据，后续可以替换为真实企业 API。

---

## 系统工作流程

```text
客户提交工单
    ↓
本地规则初步分析
    ↓
客服知识库检索
    ↓
通义千问分析工单
    ↓
Agent 判断是否需要工具
    ↓
执行订单、物流、退款或账号查询
    ↓
根据工具结果生成客服回复
    ↓
保存到 SQLite 数据库
    ↓
客服审核并发送最终回复
```

---

## 技术栈

- Python
- Streamlit
- SQLite
- Pandas
- 通义千问大模型
- 阿里云百炼 OpenAI 兼容接口
- Python logging
- python-dotenv

---

## 项目结构

```text
.
├── app.py                 # Streamlit网页入口
├── database.py            # SQLite数据库操作
├── knowledge_base.py      # 本地客服知识库
├── ai_analyzer.py         # 智能分析总流程
├── llm_analyzer.py        # 通义千问调用模块
├── agent_tools.py         # 模拟业务工具
├── agent_runner.py        # 工具统一调度器
├── agent_planner.py       # Agent工具规划
├── agent_executor.py      # Agent工具执行
├── agent_responder.py     # 根据工具结果生成回复
├── app_logger.py          # 系统日志模块
├── requirements.txt       # Python依赖
├── .gitignore             # Git忽略配置
└── README.md              # 项目说明
```

---

## 本地运行方法

### 1. 克隆项目

```bash
git clone 你的GitHub项目地址
cd 你的项目文件夹
```

### 2. 创建虚拟环境

Windows：

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS 或 Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. 安装依赖

```bash
python -m pip install -r requirements.txt
```

### 4. 配置大模型密钥

在项目根目录创建：

```text
.env
```

写入：

```env
DASHSCOPE_API_KEY=你的阿里云百炼API密钥
```

不要将 `.env` 上传到 GitHub。

### 5. 初始化数据库

```bash
python database.py
```

### 6. 启动系统

```bash
streamlit run app.py
```

浏览器会自动打开系统页面。

---

## 模拟测试数据

### 物流查询

客户问题：

```text
请帮我查询订单ORD1001的快递到哪里了。
```

预期调用：

```text
query_logistics
```

### 退款查询

客户问题：

```text
请帮我查询订单ORD1002的退款进度。
```

预期调用：

```text
query_refund
```

### 账号查询

联系电话：

```text
13900139000
```

客户问题：

```text
我的账号被锁定了，请帮我查询账号状态。
```

预期调用：

```text
query_account
```

### 缺少必要信息

客户问题：

```text
我的快递一直没收到，请帮我查询。
```

预期结果：

```text
系统提示客户补充订单编号，不编造订单信息。
```

---

## 安全设计

- API Key 保存在 `.env` 文件中
- `.env` 已加入 `.gitignore`
- 本地数据库不会上传到代码仓库
- 日志不记录完整手机号和 API Key
- 大模型调用失败时自动使用本地规则
- Agent 不允许编造订单编号或业务查询结果
- 客服最终回复需要人工确认后再完成工单

---

## 当前版本

```text
V6 Agent工具调用版
```

当前版本已经实现：

- SQLite 工单管理
- 智能分类和情绪分析
- 本地知识库检索
- 通义千问大模型接入
- Agent 工具选择与执行
- 规则兜底机制
- 日志与异常处理

---

## 后续优化方向

- 接入真实订单、物流和退款接口
- 使用向量数据库升级知识库检索
- 增加用户登录和权限管理
- 增加工单处理时长统计
- 增加多轮客服对话
- 增加人工转接功能
- 增加大模型调用成本统计
- 使用 Docker 部署