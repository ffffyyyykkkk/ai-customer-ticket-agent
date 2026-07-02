from agent_planner import plan_agent_action
from agent_runner import execute_agent_tool
from app_logger import logger

def run_agent(
    customer_question,
    phone_number="",
):
    """
    执行一次完整的Agent工具流程：

    1. 通义千问判断是否需要工具
    2. 检查是否缺少必要信息
    3. 执行选中的业务工具
    4. 返回规划结果和工具执行结果
    """

    customer_question = customer_question.strip()
    phone_number = phone_number.strip()

    # 检查客户问题
    if not customer_question:
        return {
            "success": False,
            "agent_status": "执行失败",
            "need_tool": False,
            "tool_name": "",
            "tool_arguments": {},
            "planning_reason": "",
            "missing_information": "",
            "tool_success": False,
            "tool_message": "",
            "tool_data": {},
            "error": "客户问题不能为空。",
        }

    # 第一步：让大模型规划是否需要调用工具
    plan_result = plan_agent_action(
        customer_question=customer_question,
        phone_number=phone_number,
    )

    # Agent规划失败
    if not plan_result["success"]:
        logger.error(
            "Agent工具规划失败。"
        )
        return {
            "success": False,
            "agent_status": "规划失败",
            "need_tool": False,
            "tool_name": "",
            "tool_arguments": {},
            "planning_reason": "",
            "missing_information": "",
            "tool_success": False,
            "tool_message": "",
            "tool_data": {},
            "error": plan_result["error"],
        }

    # 第二步：检查是否缺少必要信息
    missing_information = plan_result[
        "missing_information"
    ]

    if missing_information:
        logger.warning(
            "Agent等待客户补充必要信息：%s",
            missing_information,
        )
        return {
            "success": True,
            "agent_status": "等待补充信息",
            "need_tool": False,
            "tool_name": "",
            "tool_arguments": {},
            "planning_reason": plan_result["reason"],
            "missing_information": missing_information,
            "tool_success": False,
            "tool_message": (
                f"需要客户补充："
                f"{missing_information}"
            ),
            "tool_data": {},
            "error": "",
        }

    # 第三步：当前问题不需要调用工具
    if not plan_result["need_tool"]:
        logger.info(
            "Agent判断当前工单无需调用业务工具。"
        )
        return {
            "success": True,
            "agent_status": "无需调用工具",
            "need_tool": False,
            "tool_name": "",
            "tool_arguments": {},
            "planning_reason": plan_result["reason"],
            "missing_information": "",
            "tool_success": False,
            "tool_message": "当前问题不需要查询业务数据。",
            "tool_data": {},
            "error": "",
        }

    # 第四步：执行大模型选择的工具
    tool_result = execute_agent_tool(
        tool_name=plan_result["tool_name"],
        tool_arguments=plan_result[
            "tool_arguments"
        ],
    )


    if tool_result["success"]:
        logger.info(
            "Agent工具执行成功，工具名称：%s",
            tool_result["tool_name"],
        )

    else:
        logger.error(
            "Agent工具执行失败，工具名称：%s",
            tool_result["tool_name"],
        )

    # 工具执行成功
    if tool_result["success"]:
        agent_status = "工具执行成功"

    # 工具执行失败
    else:
        agent_status = "工具执行失败"

    return {
        "success": True,
        "agent_status": agent_status,
        "need_tool": True,
        "tool_name": tool_result["tool_name"],
        "tool_arguments": tool_result["arguments"],
        "planning_reason": plan_result["reason"],
        "missing_information": "",
        "tool_success": tool_result["success"],
        "tool_message": tool_result["message"],
        "tool_data": tool_result["data"],
        "error": tool_result.get("error", ""),
    }

