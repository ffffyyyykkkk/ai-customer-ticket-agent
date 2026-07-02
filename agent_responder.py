import json

from agent_executor import run_agent
from llm_analyzer import call_qwen


def generate_agent_reply(
    customer_question,
    phone_number="",
):
    """
    执行Agent工具流程，并根据工具结果生成客服回复。

    执行流程：
    1. 规划是否调用工具
    2. 执行业务工具
    3. 把工具结果交给通义千问
    4. 生成最终客服回复
    """

    customer_question = customer_question.strip()
    phone_number = phone_number.strip()

    if not customer_question:
        return {
            "success": False,
            "agent_status": "执行失败",
            "tool_name": "",
            "tool_arguments": {},
            "tool_success": False,
            "tool_message": "",
            "tool_data": {},
            "planning_reason": "",
            "missing_information": "",
            "reply": "",
            "error": "客户问题不能为空。",
        }

    # 执行前面已经完成的Agent流程
    agent_result = run_agent(
        customer_question=customer_question,
        phone_number=phone_number,
    )

    # Agent规划阶段发生异常
    if not agent_result["success"]:
        return {
            "success": False,
            "agent_status": agent_result["agent_status"],
            "tool_name": "",
            "tool_arguments": {},
            "tool_success": False,
            "tool_message": "",
            "tool_data": {},
            "planning_reason": "",
            "missing_information": "",
            "reply": "",
            "error": agent_result["error"],
        }

    # 将工具数据转换成便于大模型阅读的JSON文字
    tool_data_text = json.dumps(
        agent_result["tool_data"],
        ensure_ascii=False,
        indent=2,
    )

    tool_arguments_text = json.dumps(
        agent_result["tool_arguments"],
        ensure_ascii=False,
        indent=2,
    )

    prompt = f"""
你是一名专业、谨慎的中文客服。

请根据客户问题和Agent执行结果，
生成一段可以直接发送给客户的回复。

客户问题：
{customer_question}

客户联系电话：
{phone_number or "未提供"}

Agent执行状态：
{agent_result["agent_status"]}

Agent规划原因：
{agent_result["planning_reason"] or "无"}

是否调用工具：
{"是" if agent_result["need_tool"] else "否"}

工具名称：
{agent_result["tool_name"] or "无"}

工具参数：
{tool_arguments_text}

工具执行是否成功：
{"是" if agent_result["tool_success"] else "否"}

工具执行信息：
{agent_result["tool_message"] or "无"}

工具返回数据：
{tool_data_text}

缺少的信息：
{agent_result["missing_information"] or "无"}

回复要求：

1. 只能依据上面的工具返回数据回答，
不得编造订单状态、物流位置、退款时间、
赔偿金额或账号状态。

2. 如果工具执行成功，
要用自然中文向客户说明查询结果，
不要直接复制Python字典。

3. 如果缺少必要信息，
应礼貌地请客户补充对应信息。

4. 如果工具查询失败或没有找到记录，
应明确说明暂时无法查询到，
并建议核对编号或转交人工客服。

5. 如果当前问题不需要调用工具，
应说明已经记录客户问题，
并给出合理的下一步处理建议。

6. 回复应简洁、礼貌，
不要提到“Agent”“Python”“模拟数据”
或“大模型”等内部技术名称。

只返回最终客服回复，
不要使用JSON，
不要使用Markdown代码块，
不要添加解释文字。
"""

    qwen_result = call_qwen(prompt)

    # 大模型生成回复失败
    if not qwen_result["success"]:
        return {
            "success": False,
            "agent_status": agent_result["agent_status"],
            "tool_name": agent_result["tool_name"],
            "tool_arguments": agent_result[
                "tool_arguments"
            ],
            "tool_success": agent_result["tool_success"],
            "tool_message": agent_result["tool_message"],
            "tool_data": agent_result["tool_data"],
            "planning_reason": agent_result[
                "planning_reason"
            ],
            "missing_information": agent_result[
                "missing_information"
            ],
            "reply": "",
            "error": qwen_result["error"],
        }

    reply = qwen_result["content"].strip()

    if not reply:
        return {
            "success": False,
            "agent_status": agent_result["agent_status"],
            "tool_name": agent_result["tool_name"],
            "tool_arguments": agent_result[
                "tool_arguments"
            ],
            "tool_success": agent_result["tool_success"],
            "tool_message": agent_result["tool_message"],
            "tool_data": agent_result["tool_data"],
            "planning_reason": agent_result[
                "planning_reason"
            ],
            "missing_information": agent_result[
                "missing_information"
            ],
            "reply": "",
            "error": "通义千问没有生成有效回复。",
        }

    return {
        "success": True,
        "agent_status": agent_result["agent_status"],
        "tool_name": agent_result["tool_name"],
        "tool_arguments": agent_result[
            "tool_arguments"
        ],
        "tool_success": agent_result["tool_success"],
        "tool_message": agent_result["tool_message"],
        "tool_data": agent_result["tool_data"],
        "planning_reason": agent_result[
            "planning_reason"
        ],
        "missing_information": agent_result[
            "missing_information"
        ],
        "reply": reply,
        "error": "",
    }

