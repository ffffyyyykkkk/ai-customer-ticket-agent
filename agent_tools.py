# Agent业务工具模块
# 当前使用模拟数据，后续可以替换成真实业务接口


# 模拟订单数据
ORDER_DATA = {
    "ORD1001": {
        "customer_name": "张三",
        "product_name": "无线蓝牙耳机",
        "order_status": "已发货",
        "payment_status": "已支付",
        "amount": 299.00,
    },
    "ORD1002": {
        "customer_name": "李四",
        "product_name": "机械键盘",
        "order_status": "已完成",
        "payment_status": "已支付",
        "amount": 499.00,
    },
    "ORD1003": {
        "customer_name": "王五",
        "product_name": "智能手表",
        "order_status": "待发货",
        "payment_status": "已支付",
        "amount": 899.00,
    },
}


# 模拟物流数据
LOGISTICS_DATA = {
    "ORD1001": {
        "company": "顺丰速运",
        "tracking_number": "SF1234567890",
        "status": "运输中",
        "latest_location": "上海转运中心",
        "latest_time": "2026-06-27 10:30",
    },
    "ORD1002": {
        "company": "京东物流",
        "tracking_number": "JD9876543210",
        "status": "已签收",
        "latest_location": "客户本人签收",
        "latest_time": "2026-06-25 15:20",
    },
}


# 模拟退款数据
REFUND_DATA = {
    "ORD1002": {
        "refund_status": "退款处理中",
        "refund_amount": 499.00,
        "estimated_days": "1至3个工作日",
    },
}


# 模拟账号数据
ACCOUNT_DATA = {
    "13800138000": {
        "account_status": "正常",
        "login_locked": False,
        "risk_level": "低风险",
    },
    "13900139000": {
        "account_status": "临时锁定",
        "login_locked": True,
        "risk_level": "中风险",
    },
}


def query_order(order_id):
    """
    根据订单编号查询订单信息。
    """

    order_id = order_id.strip().upper()

    if not order_id:
        return {
            "success": False,
            "message": "订单编号不能为空。",
            "data": {},
        }

    order = ORDER_DATA.get(order_id)

    if not order:
        return {
            "success": False,
            "message": f"没有找到订单 {order_id}。",
            "data": {},
        }

    return {
        "success": True,
        "message": "订单查询成功。",
        "data": {
            "order_id": order_id,
            **order,
        },
    }


def query_logistics(order_id):
    """
    根据订单编号查询物流信息。
    """

    order_id = order_id.strip().upper()

    if not order_id:
        return {
            "success": False,
            "message": "订单编号不能为空。",
            "data": {},
        }

    logistics = LOGISTICS_DATA.get(order_id)

    if not logistics:
        return {
            "success": False,
            "message": (
                f"订单 {order_id} 暂时没有物流信息。"
            ),
            "data": {},
        }

    return {
        "success": True,
        "message": "物流查询成功。",
        "data": {
            "order_id": order_id,
            **logistics,
        },
    }


def query_refund(order_id):
    """
    根据订单编号查询退款状态。
    """

    order_id = order_id.strip().upper()

    if not order_id:
        return {
            "success": False,
            "message": "订单编号不能为空。",
            "data": {},
        }

    refund = REFUND_DATA.get(order_id)

    if not refund:
        return {
            "success": False,
            "message": (
                f"订单 {order_id} 暂时没有退款记录。"
            ),
            "data": {},
        }

    return {
        "success": True,
        "message": "退款状态查询成功。",
        "data": {
            "order_id": order_id,
            **refund,
        },
    }


def query_account(phone_number):
    """
    根据手机号查询账号状态。
    """

    phone_number = phone_number.strip()

    if not phone_number:
        return {
            "success": False,
            "message": "手机号不能为空。",
            "data": {},
        }

    account = ACCOUNT_DATA.get(phone_number)

    if not account:
        return {
            "success": False,
            "message": (
                f"没有找到手机号 {phone_number} "
                "对应的账号信息。"
            ),
            "data": {},
        }

    return {
        "success": True,
        "message": "账号状态查询成功。",
        "data": {
            "phone_number": phone_number,
            **account,
        },
    }

