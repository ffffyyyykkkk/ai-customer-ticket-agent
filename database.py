import json
import sqlite3
from datetime import datetime
from pathlib import Path
from app_logger import logger


# 数据库文件保存在当前项目文件夹
DB_PATH = Path(__file__).parent / "tickets.db"


def get_connection():
    """创建数据库连接。"""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def parse_json_text(json_text):
    """
    把数据库中的JSON文本转换成Python字典。

    数据为空或格式错误时返回空字典，
    防止旧数据导致程序报错。
    """

    try:
        data = json.loads(
            json_text or "{}"
        )

        if isinstance(data, dict):
            return data

        return {}

    except (
        json.JSONDecodeError,
        TypeError,
    ):
        return {}


def init_database():
    """初始化工单数据库。"""
    connection = get_connection()

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone_number TEXT NOT NULL,
            customer_question TEXT NOT NULL,
            category TEXT NOT NULL,
            urgency TEXT NOT NULL,
            sentiment TEXT NOT NULL DEFAULT '中性',
            reply_suggestion TEXT NOT NULL DEFAULT '',
            knowledge_title TEXT NOT NULL DEFAULT '',
            knowledge_answer TEXT NOT NULL DEFAULT '',
            problem_summary TEXT NOT NULL DEFAULT '',
            analysis_source TEXT NOT NULL DEFAULT '',
            llm_error TEXT NOT NULL DEFAULT '',

            agent_status TEXT NOT NULL DEFAULT '',
            agent_tool_name TEXT NOT NULL DEFAULT '',
            agent_tool_arguments TEXT NOT NULL DEFAULT '{}',
            agent_tool_success INTEGER NOT NULL DEFAULT 0,
            agent_tool_message TEXT NOT NULL DEFAULT '',
            agent_tool_data TEXT NOT NULL DEFAULT '{}',
            agent_planning_reason TEXT NOT NULL DEFAULT '',
            agent_missing_information TEXT NOT NULL DEFAULT '',
            agent_error TEXT NOT NULL DEFAULT '',

            status TEXT NOT NULL DEFAULT '待处理',
            created_at TEXT NOT NULL
        )
        """
    )

    # 兼容已经创建过的旧数据库
    columns = connection.execute(
        "PRAGMA table_info(tickets)"
    ).fetchall()

    column_names = [column["name"] for column in columns]

    if "phone_number" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN phone_number TEXT NOT NULL DEFAULT ''
            """
        )

    # 兼容已经创建过的旧数据库：增加处理人字段
    if "handler" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN handler TEXT NOT NULL DEFAULT ''
            """
        )

    # 兼容已经创建过的旧数据库：增加处理备注字段
    if "processing_note" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN processing_note TEXT NOT NULL DEFAULT ''
            """
        )

    # 兼容已经创建过的旧数据库：增加客户情绪字段
    if "sentiment" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN sentiment TEXT NOT NULL DEFAULT '中性'
            """
        )

    # 兼容已经创建过的旧数据库：增加智能回复建议字段
    if "reply_suggestion" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN reply_suggestion TEXT NOT NULL DEFAULT ''
            """
        )
    # 兼容已经创建过的旧数据库：增加知识标题字段
    if "knowledge_title" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN knowledge_title TEXT NOT NULL DEFAULT ''
            """
        )


    # 兼容已经创建过的旧数据库：增加知识答案字段
    if "knowledge_answer" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN knowledge_answer TEXT NOT NULL DEFAULT ''
            """
        )

        # 兼容旧数据库：增加问题摘要字段
    if "problem_summary" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN problem_summary TEXT NOT NULL DEFAULT ''
            """
        )

    # 兼容旧数据库：增加分析来源字段
    if "analysis_source" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN analysis_source TEXT NOT NULL DEFAULT ''
            """
        )

    # 兼容旧数据库：增加大模型错误字段
    if "llm_error" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN llm_error TEXT NOT NULL DEFAULT ''
            """
        )
    

        # 兼容旧数据库：增加Agent执行状态字段
    if "agent_status" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN agent_status TEXT NOT NULL DEFAULT ''
            """
        )

    # 兼容旧数据库：增加Agent工具名称字段
    if "agent_tool_name" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN agent_tool_name TEXT NOT NULL DEFAULT ''
            """
        )

    # 兼容旧数据库：增加Agent工具参数字段
    if "agent_tool_arguments" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN agent_tool_arguments TEXT NOT NULL DEFAULT '{}'
            """
        )

    # 兼容旧数据库：增加工具执行结果字段
    if "agent_tool_success" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN agent_tool_success INTEGER NOT NULL DEFAULT 0
            """
        )

    # 兼容旧数据库：增加工具执行说明字段
    if "agent_tool_message" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN agent_tool_message TEXT NOT NULL DEFAULT ''
            """
        )

    # 兼容旧数据库：增加工具返回数据字段
    if "agent_tool_data" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN agent_tool_data TEXT NOT NULL DEFAULT '{}'
            """
        )

    # 兼容旧数据库：增加Agent规划原因字段
    if "agent_planning_reason" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN agent_planning_reason TEXT NOT NULL DEFAULT ''
            """
        )

    # 兼容旧数据库：增加缺少信息字段
    if "agent_missing_information" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN agent_missing_information TEXT NOT NULL DEFAULT ''
            """
        )

    # 兼容旧数据库：增加Agent错误字段
    if "agent_error" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN agent_error TEXT NOT NULL DEFAULT ''
            """
        )

    # 兼容已经创建过的旧数据库：增加客服最终回复字段
    if "final_reply" not in column_names:
        connection.execute(
            """
            ALTER TABLE tickets
            ADD COLUMN final_reply TEXT NOT NULL DEFAULT ''
            """
        )

    connection.commit()
    connection.close()
    logger.info(
        "SQLite数据库初始化完成。"
    )


def add_ticket(
    customer_name,
    phone_number,
    customer_question,
    category,
    urgency,
    sentiment,
    reply_suggestion,
    knowledge_title,
    knowledge_answer,
    problem_summary="",
    analysis_source="",
    llm_error="",
    agent_status="",
    agent_tool_name="",
    agent_tool_arguments=None,
    agent_tool_success=False,
    agent_tool_message="",
    agent_tool_data=None,
    agent_planning_reason="",
    agent_missing_information="",
    agent_error="",
):
    """向数据库添加一条新工单。"""
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Python字典不能直接保存到SQLite，
    # 先转换成JSON文本
    agent_tool_arguments_text = json.dumps(
        agent_tool_arguments or {},
        ensure_ascii=False,
    )

    agent_tool_data_text = json.dumps(
        agent_tool_data or {},
        ensure_ascii=False,
    )

    # SQLite使用0和1保存布尔值
    agent_tool_success_value = (
        1 if agent_tool_success else 0
    )

    connection = get_connection()

    cursor = connection.execute(
        """
        INSERT INTO tickets (
            customer_name,
            phone_number,
            customer_question,
            category,
            urgency,
            sentiment,
            reply_suggestion,
            knowledge_title,
            knowledge_answer,
            problem_summary,
            analysis_source,
            llm_error,
            agent_status,
            agent_tool_name,
            agent_tool_arguments,
            agent_tool_success,
            agent_tool_message,
            agent_tool_data,
            agent_planning_reason,
            agent_missing_information,
            agent_error,
            status,
            created_at
        )
        VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
        )
        """,
        (
            customer_name,
            phone_number,
            customer_question,
            category,
            urgency,
            sentiment,
            reply_suggestion,
            knowledge_title,
            knowledge_answer,
            problem_summary,
            analysis_source,
            llm_error,
            agent_status,
            agent_tool_name,
            agent_tool_arguments_text,
            agent_tool_success_value,
            agent_tool_message,
            agent_tool_data_text,
            agent_planning_reason,
            agent_missing_information,
            agent_error,
            "待处理",
            created_at,
        ),
    )

    connection.commit()

    ticket_id = cursor.lastrowid

    connection.close()

    return ticket_id


def get_all_tickets():
    """读取数据库中的全部工单。"""
    connection = get_connection()

    rows = connection.execute(
        """
        SELECT
            id,
            customer_name,
            phone_number,
            customer_question,
            category,
            urgency,
            sentiment,
            reply_suggestion,
            knowledge_title,
            knowledge_answer,
            problem_summary,
            analysis_source,
            llm_error,
            agent_status,
            agent_tool_name,
            agent_tool_arguments,
            agent_tool_success,
            agent_tool_message,
            agent_tool_data,
            agent_planning_reason,
            agent_missing_information,
            agent_error,
            final_reply,
            status,
            created_at,
            handler,
            processing_note
        FROM tickets
        ORDER BY id DESC
        """
    ).fetchall()

    connection.close()

    tickets = []

    for row in rows:
        ticket = {
            "数据库ID": row["id"],
            "工单编号": f"T{row['id']:04d}",
            "客户名称": row["customer_name"],
            "联系电话": row["phone_number"],
            "客户问题": row["customer_question"],
            "问题类别": row["category"],
            "紧急程度": row["urgency"],
            "客户情绪": row["sentiment"],
            "智能回复建议": row["reply_suggestion"],
            "知识库标题": row["knowledge_title"],
            "知识库答案": row["knowledge_answer"],
            "问题摘要": row["problem_summary"],
            "分析来源": row["analysis_source"],
            "大模型错误": row["llm_error"],
            "Agent状态": row["agent_status"],
            "Agent工具名称": row["agent_tool_name"],
            "Agent工具参数": parse_json_text(
                row["agent_tool_arguments"]
            ),
            "Agent工具执行成功": bool(
                row["agent_tool_success"]
            ),
            "Agent工具说明": row[
                "agent_tool_message"
            ],
            "Agent工具数据": parse_json_text(
                row["agent_tool_data"]
            ),
            "Agent规划原因": row[
                "agent_planning_reason"
            ],
            "Agent缺少信息": row[
                "agent_missing_information"
            ],
            "Agent错误": row["agent_error"],
            "最终回复": row["final_reply"],
            "处理状态": row["status"],
            "创建时间": row["created_at"],
            "处理人": row["handler"],
            "处理备注": row["processing_note"],
        }

        tickets.append(ticket)

    return tickets

def get_filtered_tickets(
    status_filter,
    category_filter,
    keyword,
):
    """
    根据处理状态和问题类别查询工单。
    """

    connection = get_connection()

    # 先写基础查询语句
    sql = """
        SELECT
            id,
            customer_name,
            phone_number,
            customer_question,
            category,
            urgency,
            sentiment,
            reply_suggestion,
            knowledge_title,
            knowledge_answer,
            problem_summary,
            analysis_source,
            llm_error,
            agent_status,
            agent_tool_name,
            agent_tool_arguments,
            agent_tool_success,
            agent_tool_message,
            agent_tool_data,
            agent_planning_reason,
            agent_missing_information,
            agent_error,
            final_reply,
            status,
            created_at,
            handler,
            processing_note
        FROM tickets
        WHERE 1 = 1
    """

    # 用列表保存需要传入SQL的参数
    parameters = []

    # 用户选择了具体状态时，增加状态条件
    if status_filter != "全部状态":
        sql += " AND status = ?"
        parameters.append(status_filter)

    # 用户选择了具体类别时，增加类别条件
    if category_filter != "全部类别":
        sql += " AND category = ?"
        parameters.append(category_filter)
    
        # 去掉关键词两边的空格
    keyword = keyword.strip()

    # 只有输入关键词时，才增加SQL条件和对应参数
    if keyword:
        sql += """
            AND (
                customer_name LIKE ?
                OR phone_number LIKE ?
                OR customer_question LIKE ?
            )
        """

        keyword_pattern = f"%{keyword}%"

        parameters.extend(
            [
                keyword_pattern,
                keyword_pattern,
                keyword_pattern,
            ]
        )

    # 最新工单排在前面
    sql += " ORDER BY id DESC"

    rows = connection.execute(
        sql,
        parameters,
    ).fetchall()

    connection.close()

    filtered_tickets = []

    for row in rows:
        ticket = {
            "数据库ID": row["id"],
            "工单编号": f"T{row['id']:04d}",
            "客户名称": row["customer_name"],
            "联系电话": row["phone_number"],
            "客户问题": row["customer_question"],
            "问题类别": row["category"],
            "紧急程度": row["urgency"],
            "客户情绪": row["sentiment"],
            "智能回复建议": row["reply_suggestion"],
            "知识库标题": row["knowledge_title"],
            "知识库答案": row["knowledge_answer"],
            "问题摘要": row["problem_summary"],
            "分析来源": row["analysis_source"],
            "大模型错误": row["llm_error"],
            "Agent状态": row["agent_status"],
            "Agent工具名称": row["agent_tool_name"],
            "Agent工具参数": parse_json_text(
                row["agent_tool_arguments"]
            ),
            "Agent工具执行成功": bool(
                row["agent_tool_success"]
            ),
            "Agent工具说明": row[
                "agent_tool_message"
            ],
            "Agent工具数据": parse_json_text(
                row["agent_tool_data"]
            ),
            "Agent规划原因": row[
                "agent_planning_reason"
            ],
            "Agent缺少信息": row[
                "agent_missing_information"
            ],
            "Agent错误": row["agent_error"],
            "最终回复": row["final_reply"],
            "处理状态": row["status"],
            "创建时间": row["created_at"],
            "处理人": row["handler"],
            "处理备注": row["processing_note"],
        }

        filtered_tickets.append(ticket)

    return filtered_tickets

def update_ticket_status(ticket_id, new_status):
    """修改指定工单的处理状态。"""
    connection = get_connection()

    connection.execute(
        """
        UPDATE tickets
        SET status = ?
        WHERE id = ?
        """,
        (new_status, ticket_id),
    )

    connection.commit()
    connection.close()




def update_ticket_processing(
    ticket_id,
    handler,
    processing_note,
):
    """
    修改指定工单的处理人和处理备注。

    修改成功返回True;
    没有找到对应工单则返回False。
    """
    connection = get_connection()

    cursor = connection.execute(
        """
        UPDATE tickets
        SET
            handler = ?,
            processing_note = ?
        WHERE id = ?
        """,
        (
            handler,
            processing_note,
            ticket_id,
        ),
    )

    connection.commit()

    updated_count = cursor.rowcount

    connection.close()

    return updated_count > 0


def update_ticket_information(
    ticket_id,
    customer_name,
    phone_number,
    customer_question,
    category,
    urgency,
):
    """
    修改指定工单的基本信息。

    修改成功返回True;
    没找到对应工单则返回False。
    """
    connection = get_connection()

    cursor = connection.execute(
        """
        UPDATE tickets
        SET
            customer_name = ?,
            phone_number = ?,
            customer_question = ?,
            category = ?,
            urgency = ?
        WHERE id = ?
        """,
        (
            customer_name,
            phone_number,
            customer_question,
            category,
            urgency,
            ticket_id,
        ),
    )

    connection.commit()

    updated_count = cursor.rowcount

    connection.close()

    return updated_count > 0



def delete_ticket(ticket_id):
    """
    根据数据库ID删除一条工单。

    删除成功返回True;
    没找到对应工单则返回False。
    """
    connection = get_connection()

    cursor = connection.execute(
        """
        DELETE FROM tickets
        WHERE id = ?
        """,
        (ticket_id,),
    )

    connection.commit()

    deleted_count = cursor.rowcount

    connection.close()

    return deleted_count > 0
def update_ticket_ai_analysis(
    ticket_id,
    category,
    urgency,
    sentiment,
    reply_suggestion,
    knowledge_title,
    knowledge_answer,
    problem_summary="",
    analysis_source="",
    llm_error="",
    agent_status="",
    agent_tool_name="",
    agent_tool_arguments=None,
    agent_tool_success=False,
    agent_tool_message="",
    agent_tool_data=None,
    agent_planning_reason="",
    agent_missing_information="",
    agent_error="",
):
    """
    更新指定工单的智能分析结果。

    更新成功返回True;
    没有找到对应工单返回False。
    """

    agent_tool_arguments_text = json.dumps(
        agent_tool_arguments or {},
        ensure_ascii=False,
    )

    agent_tool_data_text = json.dumps(
        agent_tool_data or {},
        ensure_ascii=False,
    )

    agent_tool_success_value = (
        1 if agent_tool_success else 0
    )

    connection = get_connection()

    cursor = connection.execute(
        """
        UPDATE tickets
        SET
            category = ?,
            urgency = ?,
            sentiment = ?,
            reply_suggestion = ?,
            knowledge_title = ?,
            knowledge_answer = ?,
            problem_summary = ?,
            analysis_source = ?,
            llm_error = ?,
            agent_status = ?,
            agent_tool_name = ?,
            agent_tool_arguments = ?,
            agent_tool_success = ?,
            agent_tool_message = ?,
            agent_tool_data = ?,
            agent_planning_reason = ?,
            agent_missing_information = ?,
            agent_error = ?
        WHERE id = ?
        """,
        (
            category,
            urgency,
            sentiment,
            reply_suggestion,
            knowledge_title,
            knowledge_answer,
            problem_summary,
            analysis_source,
            llm_error,
            agent_status,
            agent_tool_name,
            agent_tool_arguments_text,
            agent_tool_success_value,
            agent_tool_message,
            agent_tool_data_text,
            agent_planning_reason,
            agent_missing_information,
            agent_error,
            ticket_id,
        ),
    )

    connection.commit()

    updated_count = cursor.rowcount

    connection.close()

    return updated_count > 0


def update_ticket_final_reply(
    ticket_id,
    final_reply,
):
    """
    保存客服确认后的最终回复。

    保存成功返回True;
    没有找到对应工单返回False。
    """
    connection = get_connection()

    cursor = connection.execute(
        """
        UPDATE tickets
        SET final_reply = ?
        WHERE id = ?
        """,
        (
            final_reply,
            ticket_id,
        ),
    )

    connection.commit()

    updated_count = cursor.rowcount

    connection.close()

    return updated_count > 0


def complete_ticket_with_reply(
    ticket_id,
    final_reply,
):
    """
    保存客服最终回复，并把工单状态改为“已完成”。

    操作成功返回True；
    没找到对应工单返回False。
    """
    connection = get_connection()

    cursor = connection.execute(
        """
        UPDATE tickets
        SET
            final_reply = ?,
            status = '已完成'
        WHERE id = ?
        """,
        (
            final_reply,
            ticket_id,
        ),
    )

    connection.commit()

    updated_count = cursor.rowcount

    connection.close()

    return updated_count > 0
if __name__ == "__main__":
    init_database()

    print("数据库初始化成功。")
    print(f"数据库文件位置：{DB_PATH}")