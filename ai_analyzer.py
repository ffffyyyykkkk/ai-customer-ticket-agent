from knowledge_base import search_knowledge
from llm_analyzer import analyze_ticket_with_qwen
from agent_responder import generate_agent_reply
# 工单智能分析模块
# 当前版本先使用关键词规则进行分析
# 后续可以把这里替换成真正的大模型分析


# 不同问题类别对应的关键词
CATEGORY_KEYWORDS = {
    "账号问题": [
        "账号",
        "登录",
        "密码",
        "验证码",
        "注册",
        "用户名",
        "账户",
        "无法登录",
    ],
    "支付问题": [
        "支付",
        "付款",
        "扣款",
        "退款",
        "银行卡",
        "支付宝",
        "微信支付",
        "发票",
    ],
    "物流问题": [
        "物流",
        "快递",
        "发货",
        "收货",
        "配送",
        "包裹",
        "订单没到",
        "物流信息",
    ],
    "产品问题": [
        "产品",
        "商品",
        "质量",
        "损坏",
        "不能使用",
        "故障",
        "功能",
        "型号",
    ],
    "售后问题": [
        "售后",
        "退货",
        "换货",
        "维修",
        "保修",
        "退换",
    ],
    "投诉建议": [
        "投诉",
        "建议",
        "态度",
        "服务差",
        "不满意",
        "体验差",
    ],
}


# 非常紧急关键词
VERY_URGENT_KEYWORDS = [
    "非常紧急",
    "立刻",
    "马上",
    "立即",
    "严重",
    "造成损失",
    "账号被盗",
    "重复扣款",
    "无法使用",
]


# 一般紧急关键词
URGENT_KEYWORDS = [
    "紧急",
    "尽快",
    "着急",
    "急用",
    "一直没有",
    "多次联系",
    "长时间",
]


# 负面情绪关键词
NEGATIVE_KEYWORDS = [
    "生气",
    "愤怒",
    "失望",
    "不满意",
    "投诉",
    "差劲",
    "糟糕",
    "骗人",
    "垃圾",
    "着急",
    "烦",
    "无语",
]


# 正面情绪关键词
POSITIVE_KEYWORDS = [
    "感谢",
    "谢谢",
    "满意",
    "很好",
    "不错",
    "辛苦了",
    "麻烦了",
]


def detect_category(customer_question):
    """
    根据客户问题中的关键词判断问题类别。
    """

    # 用字典保存每一个类别匹配到的关键词数量
    category_scores = {}

    for category, keywords in CATEGORY_KEYWORDS.items():
        score = 0

        for keyword in keywords:
            if keyword in customer_question:
                score += 1

        category_scores[category] = score

    # 找出得分最高的问题类别
    best_category = max(
        category_scores,
        key=category_scores.get,
    )

    # 如果所有类别都没有匹配到关键词
    if category_scores[best_category] == 0:
        return "其他问题"

    return best_category


def detect_urgency(customer_question):
    """
    根据关键词判断工单紧急程度。
    """

    for keyword in VERY_URGENT_KEYWORDS:
        if keyword in customer_question:
            return "非常紧急"

    for keyword in URGENT_KEYWORDS:
        if keyword in customer_question:
            return "紧急"

    return "普通"


def detect_sentiment(customer_question):
    """
    根据正面和负面关键词判断客户情绪。
    """

    negative_score = 0
    positive_score = 0

    for keyword in NEGATIVE_KEYWORDS:
        if keyword in customer_question:
            negative_score += 1

    for keyword in POSITIVE_KEYWORDS:
        if keyword in customer_question:
            positive_score += 1

    if negative_score > positive_score:
        return "负面"

    if positive_score > negative_score:
        return "正面"

    return "中性"


def generate_reply_suggestion(
    category,
    urgency,
    sentiment,
    knowledge_title,
    knowledge_answer,
):
    """
    根据问题类别、紧急程度和客户情绪，
    生成客服回复建议。
    """

    # 不同问题类别对应的回复内容
    category_replies = {
        "账号问题": (
            "我们会尽快核实您的账号状态，"
            "请确认账号、手机号或登录提示信息是否正确。"
        ),
        "支付问题": (
            "我们会尽快核实相关订单和支付记录，"
            "请暂时不要重复付款。"
        ),
        "物流问题": (
            "我们会尽快查询订单的物流状态，"
            "并与相关配送人员进行核实。"
        ),
        "产品问题": (
            "我们会进一步核实产品的具体情况，"
            "请保留相关照片、视频和购买记录。"
        ),
        "售后问题": (
            "我们会按照售后处理流程核实您的情况，"
            "并尽快提供退换、维修或其他解决方案。"
        ),
        "投诉建议": (
            "您的意见我们已经记录，"
            "会将相关情况反馈给对应负责人进行处理。"
        ),
        "其他问题": (
            "我们已经记录您反馈的问题，"
            "会安排相关人员进一步核实和处理。"
        ),
    }

    # 取得对应类别的回复
    category_reply = category_replies.get(
        category,
        category_replies["其他问题"],
    )

    # 根据紧急程度生成不同说明
    if urgency == "非常紧急":
        urgency_reply = (
            "该问题已按照非常紧急工单进行优先处理。"
        )

    elif urgency == "紧急":
        urgency_reply = (
            "该问题已按照紧急工单进行处理。"
        )

    else:
        urgency_reply = (
            "我们会按照正常流程尽快处理。"
        )

    # 对负面情绪进行安抚
    if sentiment == "负面":
        sentiment_reply = (
            "给您带来的不便，我们深表歉意。"
        )

    elif sentiment == "正面":
        sentiment_reply = (
            "感谢您的理解和支持。"
        )

    else:
        sentiment_reply = ""
    
        # 如果成功匹配知识库，就使用知识库中的处理方案
    if (
        knowledge_title != "暂无相关知识"
        and knowledge_answer
    ):
        solution_reply = knowledge_answer

    # 没有匹配到知识时，继续使用原来的类别回复
    else:
        solution_reply = category_reply

    # 拼接完整回复
    reply_suggestion = (
        "您好，您的问题我们已经收到。"
        f"{sentiment_reply}"
        f"{solution_reply}"
        f"{urgency_reply}"
        "后续处理结果会及时向您反馈，感谢您的耐心等待。"
    )

    return reply_suggestion


def analyze_ticket(customer_question,phone_number="",):
    
    """
    对一条客户问题进行综合分析。

    优先使用通义千问大模型；
    如果大模型调用失败，则自动使用本地规则分析。
    """

    customer_question = customer_question.strip()
    phone_number = phone_number.strip()

    # 先执行原来的本地规则分析
    # 这些结果在大模型调用失败时作为备用方案
    rule_category = detect_category(
        customer_question
    )

    rule_urgency = detect_urgency(
        customer_question
    )

    rule_sentiment = detect_sentiment(
        customer_question
    )

    # 检索本地客服知识库
    knowledge_result = search_knowledge(
        customer_question
    )

    # 执行Agent业务工具流程
    agent_result = generate_agent_reply(
        customer_question=customer_question,
        phone_number=phone_number,
    )

    # 调用通义千问进行智能分析
    qwen_result = analyze_ticket_with_qwen(
        customer_question
    )

    # 大模型调用成功，并且生成了回复
    if (
        qwen_result["success"]
        and qwen_result["reply_suggestion"].strip()
    ):
        category = qwen_result["category"]
        urgency = qwen_result["urgency"]
        sentiment = qwen_result["sentiment"]
        summary = qwen_result["summary"]
        # Agent成功生成回复时，
        # 优先使用结合业务查询结果的回复
        if (
            agent_result["success"]
            and agent_result["reply"].strip()
        ):
            reply_suggestion = agent_result["reply"]

        else:
            reply_suggestion = qwen_result[
                "reply_suggestion"
            ]

        analysis_source = "通义千问大模型"
        llm_error = ""

    # 大模型调用失败，自动使用原来的规则分析
    else:
        category = rule_category
        urgency = rule_urgency
        sentiment = rule_sentiment

        # 规则模式下生成简单的问题摘要
        summary = customer_question[:50]

        if len(customer_question) > 50:
            summary += "……"

        # 使用原来的规则回复生成函数
        reply_suggestion = generate_reply_suggestion(
            category=category,
            urgency=urgency,
            sentiment=sentiment,
            knowledge_title=knowledge_result["title"],
            knowledge_answer=knowledge_result["answer"],
        )

        analysis_source = "本地规则兜底"
        llm_error = qwen_result.get(
            "error",
            "大模型没有生成有效回复。",
        )

    
        # 整理Agent执行信息
    agent_status = agent_result.get(
        "agent_status",
        "执行失败",
    )

    agent_tool_name = agent_result.get(
        "tool_name",
        "",
    )

    agent_tool_arguments = agent_result.get(
        "tool_arguments",
        {},
    )

    agent_tool_success = agent_result.get(
        "tool_success",
        False,
    )

    agent_tool_message = agent_result.get(
        "tool_message",
        "",
    )

    agent_tool_data = agent_result.get(
        "tool_data",
        {},
    )

    agent_planning_reason = agent_result.get(
        "planning_reason",
        "",
    )

    agent_missing_information = agent_result.get(
        "missing_information",
        "",
    )

    agent_error = agent_result.get(
        "error",
        "",
    )


    analysis_result = {
        "category": category,
        "urgency": urgency,
        "sentiment": sentiment,
        "summary": summary,
        "knowledge_id": knowledge_result["id"],
        "knowledge_title": knowledge_result["title"],
        "knowledge_answer": knowledge_result["answer"],
        "knowledge_score": knowledge_result["score"],
        "matched_keywords": knowledge_result[
            "matched_keywords"
        ],
        "reply_suggestion": reply_suggestion,
        "analysis_source": analysis_source,
        "llm_error": llm_error,

        # Agent执行结果
        "agent_status": agent_status,
        "agent_tool_name": agent_tool_name,
        "agent_tool_arguments": agent_tool_arguments,
        "agent_tool_success": agent_tool_success,
        "agent_tool_message": agent_tool_message,
        "agent_tool_data": agent_tool_data,
        "agent_planning_reason": agent_planning_reason,
        "agent_missing_information": (
            agent_missing_information
        ),
        "agent_error": agent_error,
    }

    return analysis_result


