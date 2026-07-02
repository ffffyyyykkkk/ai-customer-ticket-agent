from agent_tools import (
    query_account,
    query_logistics,
    query_order,
    query_refund,
)


# Agent可以使用的工具说明
# 后面会把这些说明交给通义千问，
# 让大模型根据客户问题选择合适的工具。
TOOL_DEFINITIONS = {
    "query_order": {
        "description": (
            "根据订单编号查询商品名称、"
            "订单状态、支付状态和订单金额。"
        ),
        "required_argument": "order_id",
        "argument_description": (
            "订单编号，例如ORD1001。"
        ),
    },
    "query_logistics": {
        "description": (
            "根据订单编号查询物流公司、"
            "物流单号、运输状态和最新物流位置。"
        ),
        "required_argument": "order_id",
        "argument_description": (
            "订单编号，例如ORD1001。"
        ),
    },
    "query_refund": {
        "description": (
            "根据订单编号查询退款状态、"
            "退款金额和预计到账时间。"
        ),
        "required_argument": "order_id",
        "argument_description": (
            "订单编号，例如ORD1002。"
        ),
    },
    "query_account": {
        "description": (
            "根据手机号码查询账号状态、"
            "登录锁定状态和账号风险等级。"
        ),
        "required_argument": "phone_number",
        "argument_description": (
            "客户手机号码，例如13800138000。"
        ),
    },
}


# 工具名称和真实Python函数之间的对应关系
TOOL_FUNCTIONS = {
    "query_order": query_order,
    "query_logistics": query_logistics,
    "query_refund": query_refund,
    "query_account": query_account,
}


def execute_agent_tool(
    tool_name,
    tool_arguments,
):
    """
    根据工具名称和参数执行对应的业务工具。

    tool_name示例：
    query_logistics

    tool_arguments示例：
    {
        "order_id": "ORD1001"
    }
    """

    # 检查工具是否存在
    if tool_name not in TOOL_FUNCTIONS:
        return {
            "success": False,
            "tool_name": tool_name,
            "arguments": tool_arguments,
            "message": (
                f"系统中不存在工具：{tool_name}"
            ),
            "data": {},
        }

    # 检查参数是否为字典
    if not isinstance(tool_arguments, dict):
        return {
            "success": False,
            "tool_name": tool_name,
            "arguments": {},
            "message": "工具参数必须是字典。",
            "data": {},
        }

    # 读取当前工具要求的参数名称
    required_argument = TOOL_DEFINITIONS[
        tool_name
    ]["required_argument"]

    # 取得参数值
    argument_value = str(
        tool_arguments.get(
            required_argument,
            "",
        )
    ).strip()

    # 检查必填参数
    if not argument_value:
        return {
            "success": False,
            "tool_name": tool_name,
            "arguments": tool_arguments,
            "message": (
                f"缺少必要参数："
                f"{required_argument}"
            ),
            "data": {},
        }

    try:
        # 取得对应的Python函数
        tool_function = TOOL_FUNCTIONS[
            tool_name
        ]

        # 执行工具
        tool_result = tool_function(
            argument_value
        )

        return {
            "success": tool_result["success"],
            "tool_name": tool_name,
            "arguments": {
                required_argument: argument_value,
            },
            "message": tool_result["message"],
            "data": tool_result["data"],
        }

    except Exception as error:
        return {
            "success": False,
            "tool_name": tool_name,
            "arguments": {
                required_argument: argument_value,
            },
            "message": (
                "工具执行过程中出现异常。"
            ),
            "data": {},
            "error": str(error),
        }

