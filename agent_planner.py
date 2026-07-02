import json

from agent_runner import TOOL_DEFINITIONS
from llm_analyzer import call_qwen


def build_tool_description():
    """
    把工具定义转换成便于大模型阅读的文字。
    """

    tool_lines = []

    for tool_name, tool_info in TOOL_DEFINITIONS.items():
        tool_lines.append(
            (
                f"工具名称：{tool_name}\n"
                f"工具作用：{tool_info['description']}\n"
                f"必要参数：{tool_info['required_argument']}\n"
                f"参数说明：{tool_info['argument_description']}"
            )
        )

    return "\n\n".join(tool_lines)


def plan_agent_action(
    customer_question,
    phone_number="",
):
    """
    让通义千问根据客户问题决定是否调用工具。

    返回示例：
    {
        "success": True,
        "need_tool": True,
        "tool_name": "query_logistics",
        "tool_arguments": {
            "order_id": "ORD1001"
        },
        "reason": "客户希望查询物流状态",
        "missing_information": "",
        "error": ""
    }
    """

    customer_question = customer_question.strip()
    phone_number = phone_number.strip()

    if not customer_question:
        return {
            "success": False,
            "need_tool": False,
            "tool_name": "",
            "tool_arguments": {},
            "reason": "",
            "missing_information": "",
            "error": "客户问题不能为空。",
        }

    tool_description = build_tool_description()

    prompt = f"""
你是一个客服工单Agent的工具规划模块。

请根据客户问题，判断是否需要调用业务查询工具。

客户问题：
{customer_question}

客户联系电话：
{phone_number or "未提供"}

当前可以使用的工具：

{tool_description}

判断规则：

1. 查询订单状态、商品信息或支付状态时，
使用query_order。

2. 查询快递、物流位置、是否签收时，
使用query_logistics。

3. 查询退款进度、退款金额或到账时间时，
使用query_refund。

4. 查询账号状态、账号锁定或风险状态时，
使用query_account。

5. 如果只是投诉、建议、咨询售后规则，
或者不需要查询具体业务数据，
need_tool应为false。

6. 不允许编造订单编号或手机号。

7. 如果需要订单编号，但客户问题中没有订单编号，
need_tool应为false，
并在missing_information中填写“订单编号”。

8. query_account可以使用上面提供的客户联系电话。
如果联系电话未提供，
则在missing_information中填写“联系电话”。

9. tool_name只能是下面之一：
query_order
query_logistics
query_refund
query_account
空字符串

返回格式必须是：

{{
    "need_tool": true,
    "tool_name": "工具名称",
    "tool_arguments": {{
        "参数名称": "参数值"
    }},
    "reason": "选择或不选择工具的原因",
    "missing_information": ""
}}

只返回JSON，不要使用Markdown代码块，
不要添加解释文字。
"""

    qwen_result = call_qwen(prompt)

    if not qwen_result["success"]:
        return {
            "success": False,
            "need_tool": False,
            "tool_name": "",
            "tool_arguments": {},
            "reason": "",
            "missing_information": "",
            "error": qwen_result["error"],
        }

    try:
        raw_content = qwen_result["content"].strip()

        # 防止模型偶尔添加Markdown代码块
        if raw_content.startswith("```json"):
            raw_content = raw_content[7:]

        elif raw_content.startswith("```"):
            raw_content = raw_content[3:]

        if raw_content.endswith("```"):
            raw_content = raw_content[:-3]

        raw_content = raw_content.strip()

        plan_data = json.loads(raw_content)

        need_tool = bool(
            plan_data.get(
                "need_tool",
                False,
            )
        )

        tool_name = str(
            plan_data.get(
                "tool_name",
                "",
            )
        ).strip()

        tool_arguments = plan_data.get(
            "tool_arguments",
            {},
        )

        reason = str(
            plan_data.get(
                "reason",
                "",
            )
        ).strip()

        missing_information = str(
            plan_data.get(
                "missing_information",
                "",
            )
        ).strip()

        # 检查参数格式
        if not isinstance(tool_arguments, dict):
            tool_arguments = {}

        # 检查工具名称是否合法
        valid_tool_names = list(
            TOOL_DEFINITIONS.keys()
        )

        if tool_name not in valid_tool_names:
            need_tool = False
            tool_name = ""
            tool_arguments = {}

        # 不需要工具时清空工具名称和参数
        if not need_tool:
            tool_name = ""
            tool_arguments = {}

        return {
            "success": True,
            "need_tool": need_tool,
            "tool_name": tool_name,
            "tool_arguments": tool_arguments,
            "reason": reason,
            "missing_information": missing_information,
            "error": "",
        }

    except json.JSONDecodeError:
        return {
            "success": False,
            "need_tool": False,
            "tool_name": "",
            "tool_arguments": {},
            "reason": "",
            "missing_information": "",
            "error": (
                "Agent规划结果不是有效JSON。"
                f"原始内容：{qwen_result['content']}"
            ),
        }

    except Exception as error:
        return {
            "success": False,
            "need_tool": False,
            "tool_name": "",
            "tool_arguments": {},
            "reason": "",
            "missing_information": "",
            "error": str(error),
        }

