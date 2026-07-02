# 客服知识库
# 每一条字典代表一条可以供客服参考的知识


KNOWLEDGE_BASE = [
    {
        "id": "KB001",
        "category": "账号问题",
        "title": "忘记密码或无法登录",
        "keywords": [
            "忘记密码",
            "密码错误",
            "无法登录",
            "登录不了",
            "验证码",
            "账号登录",
        ],
        "answer": (
            "请先确认输入的账号和密码是否正确。"
            "如果忘记密码，可以在登录页面点击“忘记密码”，"
            "通过绑定手机号或邮箱完成身份验证并重新设置密码。"
            "如果多次尝试后仍然无法登录，请联系人工客服核实账号状态。"
        ),
    },
    {
        "id": "KB002",
        "category": "支付问题",
        "title": "重复扣款处理办法",
        "keywords": [
            "重复扣款",
            "扣了两次",
            "多次扣款",
            "重复支付",
            "重复付款",
        ],
        "answer": (
            "请先不要再次付款，并保存订单编号和支付记录截图。"
            "部分重复扣款可能会由支付平台自动退回，"
            "如果长时间没有退款，请将相关信息提交给客服核实。"
        ),
    },
    {
        "id": "KB003",
        "category": "物流问题",
        "title": "物流长时间没有更新",
        "keywords": [
            "物流没有更新",
            "物流不更新",
            "快递没更新",
            "订单没到",
            "一直没收到",
            "没有物流信息",
        ],
        "answer": (
            "请先进入订单详情页面查看最新物流节点。"
            "如果物流信息超过48小时没有更新，"
            "客服可以联系承运商核实包裹状态。"
            "如确认包裹丢失，将根据订单情况提供补发或退款处理。"
        ),
    },
    {
        "id": "KB004",
        "category": "产品问题",
        "title": "收到的商品损坏或无法使用",
        "keywords": [
            "商品损坏",
            "产品损坏",
            "不能使用",
            "无法使用",
            "产品故障",
            "质量问题",
        ],
        "answer": (
            "请保留商品、外包装和快递面单，"
            "并拍摄能够清楚显示问题的照片或视频。"
            "客服核实情况后，会根据售后规则提供换货、维修或退款方案。"
        ),
    },
    {
        "id": "KB005",
        "category": "售后问题",
        "title": "退货退款申请流程",
        "keywords": [
            "申请退款",
            "申请退货",
            "退货退款",
            "我要退货",
            "我要退款",
            "不想要了",
        ],
        "answer": (
            "请进入订单详情页面提交退货或退款申请，"
            "选择申请原因并上传必要的证明材料。"
            "审核通过后，请按照页面提供的退货地址寄回商品，"
            "退款将在退货验收完成后按原支付方式退回。"
        ),
    },
    {
        "id": "KB006",
        "category": "投诉建议",
        "title": "服务投诉处理流程",
        "keywords": [
            "投诉客服",
            "服务态度差",
            "服务差",
            "不满意",
            "我要投诉",
            "处理太慢",
        ],
        "answer": (
            "请记录客户反映的具体时间、订单编号和事件经过。"
            "投诉内容将提交给相关负责人核实，"
            "客服应及时向客户说明受理情况和后续处理进度。"
        ),
    },
]


def search_knowledge(customer_question):
    """
    根据客户问题中的关键词检索知识库。

    找到匹配内容时，返回匹配度最高的知识；
    没有找到时，返回默认结果。
    """

    # 去掉客户问题两边多余的空格
    customer_question = customer_question.strip()

    # 客户问题为空时，直接返回默认结果
    if not customer_question:
        return {
            "id": "",
            "category": "其他问题",
            "title": "暂无相关知识",
            "answer": "客户问题为空，暂时无法检索知识库。",
            "score": 0,
            "matched_keywords": [],
        }

    # 保存当前匹配度最高的知识
    best_knowledge = None

    # 保存当前最高匹配分数
    best_score = 0

    # 保存匹配到的关键词
    best_matched_keywords = []

    # 逐条检查知识库内容
    for knowledge in KNOWLEDGE_BASE:

        matched_keywords = []

        # 检查当前知识中的每一个关键词
        for keyword in knowledge["keywords"]:
            if keyword in customer_question:
                matched_keywords.append(keyword)

        # 每匹配到一个关键词，增加1分
        score = len(matched_keywords)

        # 当前知识得分更高时，保存为最佳结果
        if score > best_score:
            best_score = score
            best_knowledge = knowledge
            best_matched_keywords = matched_keywords

    # 所有知识都没有匹配成功
    if best_knowledge is None:
        return {
            "id": "",
            "category": "其他问题",
            "title": "暂无相关知识",
            "answer": (
                "知识库中暂时没有找到与该问题直接相关的处理方案，"
                "建议转交人工客服进一步核实。"
            ),
            "score": 0,
            "matched_keywords": [],
        }

    # 返回新的字典，避免直接修改原知识库内容
    search_result = {
        "id": best_knowledge["id"],
        "category": best_knowledge["category"],
        "title": best_knowledge["title"],
        "answer": best_knowledge["answer"],
        "score": best_score,
        "matched_keywords": best_matched_keywords,
    }

    return search_result



