import json
import os

from dotenv import load_dotenv
from openai import OpenAI
from app_logger import logger
from knowledge_base import search_knowledge

# 读取项目根目录下的.env文件
load_dotenv()


# 从环境变量中读取阿里云百炼API Key
DASHSCOPE_API_KEY = os.getenv(
    "DASHSCOPE_API_KEY"
)


# 阿里云百炼OpenAI兼容接口地址
BASE_URL = (
    "https://dashscope.aliyuncs.com/"
    "compatible-mode/v1"
)


# 当前使用的通义千问模型
MODEL_NAME = "qwen-turbo"

def analyze_ticket_with_qwen(customer_question):
    """
    使用通义千问分析客户工单。

    返回内容包括：
    1. 问题类别
    2. 紧急程度
    3. 客户情绪
    4. 问题摘要
    5. 客服回复建议
    """

    customer_question = customer_question.strip()

    if not customer_question:
        return {
            "success": False,
            "category": "",
            "urgency": "",
            "sentiment": "",
            "summary": "",
            "reply_suggestion": "",
            "error": "客户问题不能为空。",
        }


    # 先在本地客服知识库中检索相关处理方案
    knowledge_result = search_knowledge(
        customer_question
    )

    # 把匹配关键词列表转换成便于阅读的文字
    matched_keywords_text = "、".join(
        knowledge_result["matched_keywords"]
    )

    if not matched_keywords_text:
        matched_keywords_text = "无"


    prompt = f"""
你是一名专业的中文客服工单分析助手。

请分析下面的客户工单，并结合客服知识库中的处理方案，
生成准确、礼貌、自然的客服回复。

客户问题：
{customer_question}

客服知识库检索结果：
知识编号：{knowledge_result["id"] or "无"}
知识类别：{knowledge_result["category"]}
知识标题：{knowledge_result["title"]}
知识答案：{knowledge_result["answer"]}
匹配分数：{knowledge_result["score"]}
匹配关键词：{matched_keywords_text}

分析要求：

1. 问题类别只能从下面选择一个：
账号问题、支付问题、物流问题、产品问题、
售后问题、投诉建议、其他问题

2. 紧急程度只能从下面选择一个：
普通、紧急、非常紧急

3. 客户情绪只能从下面选择一个：
正面、中性、负面

4. 如果知识标题不是“暂无相关知识”，
客服回复必须参考知识库答案，
但要根据客户的表达重新组织语言，
不要机械复制全部内容。

5. 如果没有匹配到相关知识，
不要捏造公司政策、退款时间、赔偿金额或处理结果，
应说明需要进一步核实。

6. 客服回复应该先回应客户情绪，
再说明处理方法和下一步操作。

返回格式必须是：
{{
    "category": "问题类别",
    "urgency": "紧急程度",
    "sentiment": "客户情绪",
    "summary": "用一句话概括客户问题",
    "reply_suggestion": "给客户的完整中文回复建议"
}}

只返回JSON,不要使用Markdown代码块,
不要添加JSON以外的解释文字。
"""

    # 调用前面已经写好的通义千问函数
    qwen_result = call_qwen(prompt)

    if not qwen_result["success"]:
        return {
            "success": False,
            "category": "",
            "urgency": "",
            "sentiment": "",
            "summary": "",
            "reply_suggestion": "",
            "error": qwen_result["error"],
        }

    try:
        # 取得大模型返回的原始文字
        raw_content = qwen_result["content"].strip()

        # 防止模型偶尔返回Markdown代码块
        if raw_content.startswith("```json"):
            raw_content = raw_content[7:]

        elif raw_content.startswith("```"):
            raw_content = raw_content[3:]

        if raw_content.endswith("```"):
            raw_content = raw_content[:-3]

        raw_content = raw_content.strip()

        # 把JSON文字转换成Python字典
        analysis_data = json.loads(raw_content)

        category = analysis_data.get(
            "category",
            "其他问题",
        )

        urgency = analysis_data.get(
            "urgency",
            "普通",
        )

        sentiment = analysis_data.get(
            "sentiment",
            "中性",
        )

        summary = analysis_data.get(
            "summary",
            "",
        )

        reply_suggestion = analysis_data.get(
            "reply_suggestion",
            "",
        )

        # 检查问题类别是否合法
        category_options = [
            "账号问题",
            "支付问题",
            "物流问题",
            "产品问题",
            "售后问题",
            "投诉建议",
            "其他问题",
        ]

        if category not in category_options:
            category = "其他问题"

        # 检查紧急程度是否合法
        urgency_options = [
            "普通",
            "紧急",
            "非常紧急",
        ]

        if urgency not in urgency_options:
            urgency = "普通"

        # 检查客户情绪是否合法
        sentiment_options = [
            "正面",
            "中性",
            "负面",
        ]

        if sentiment not in sentiment_options:
            sentiment = "中性"

        return {
            "success": True,
            "category": category,
            "urgency": urgency,
            "sentiment": sentiment,
            "summary": summary,
            "reply_suggestion": reply_suggestion,
            "error": "",
        }

    except json.JSONDecodeError:
        return {
            "success": False,
            "category": "",
            "urgency": "",
            "sentiment": "",
            "summary": "",
            "reply_suggestion": "",
            "error": (
                "大模型返回的内容不是有效JSON。"
                f"原始内容：{qwen_result['content']}"
            ),
        }

    except Exception as error:
        return {
            "success": False,
            "category": "",
            "urgency": "",
            "sentiment": "",
            "summary": "",
            "reply_suggestion": "",
            "error": str(error),
        }


def call_qwen(user_message):
    """
    调用通义千问模型。

    调用成功时返回：
    {
        "success": True,
        "content": "模型回复内容",
        "error": ""
    }

    调用失败时返回：
    {
        "success": False,
        "content": "",
        "error": "错误信息"
    }
    """

    # 去掉用户输入两边多余的空格
    user_message = user_message.strip()

    # 检查输入内容
    if not user_message:
        return {
            "success": False,
            "content": "",
            "error": "发送给大模型的内容不能为空。",
        }

    # 检查API Key是否成功读取
    if not DASHSCOPE_API_KEY:
        logger.error(
            "未读取到DASHSCOPE_API_KEY。"
        )

        return {
            "success": False,
            "content": "",
            "error": (
                "没有读取到DASHSCOPE_API_KEY，"
                "请检查.env文件。"
            ),
        }

    try:
        logger.info(
            "开始调用通义千问模型，模型名称：%s",
            MODEL_NAME,
        )
        # 创建大模型客户端
        client = OpenAI(
            api_key=DASHSCOPE_API_KEY,
            base_url=BASE_URL,
            timeout=30.0,
        )

        # 向通义千问发送请求
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是一名专业的中文客服助手。"
                        "请准确、简洁地回答用户问题。"
                    ),
                },
                {
                    "role": "user",
                    "content": user_message,
                },
            ],
            temperature=0.2,
        )

        # 取得模型回复内容
        model_reply = (
            completion
            .choices[0]
            .message
            .content
        )

        logger.info(
            "通义千问模型调用成功。"
        )

        return {
            "success": True,
            "content": model_reply,
            "error": "",
        }

    except Exception as error:
        logger.exception(
            "通义千问模型调用失败。"
        )

        return {
            "success": False,
            "content": "",
            "error": str(error),
        }


