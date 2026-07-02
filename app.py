import csv
from io import StringIO
import pandas as pd
import streamlit as st
from ai_analyzer import analyze_ticket
from app_logger import logger

from database import (
    add_ticket,
    complete_ticket_with_reply,
    delete_ticket,
    get_all_tickets,
    get_filtered_tickets,
    init_database,
    update_ticket_ai_analysis,
    update_ticket_final_reply,
    update_ticket_information,
    update_ticket_processing,
    update_ticket_status,
)

def convert_tickets_to_csv(tickets_to_export):
    """
    把工单列表转换为CSV文件数据。
    """

    # 在内存中创建一个临时文本文件
    output = StringIO()

    # 规定CSV中的列名和排列顺序
    fieldnames = [
        "工单编号",
        "客户名称",
        "联系电话",
        "客户问题",
        "问题类别",
        "紧急程度",
        "客户情绪",
        "处理状态",
        "处理人",
        "处理备注",
        "最终回复",
        "创建时间",
    ]

    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames,
        extrasaction="ignore",
    )

    # 写入第一行表头
    writer.writeheader()

    # 写入每一条工单
    writer.writerows(tickets_to_export)

    # utf-8-sig可以减少Excel打开中文CSV时出现乱码的情况
    return output.getvalue().encode("utf-8-sig")

def safely_analyze_ticket(
    customer_question,
    phone_number="",
    loading_text="正在进行智能分析，请稍候……",
):
    """
    安全调用智能分析流程。

    成功时返回分析结果；
    失败时记录日志并返回None。
    """

    try:
        with st.spinner(loading_text):
            analysis_result = analyze_ticket(
                customer_question=customer_question,
                phone_number=phone_number,
            )

        return analysis_result

    except Exception:
        logger.exception(
            "网页调用智能分析流程时发生异常。"
        )

        st.error(
            "智能分析暂时失败，请稍后重新尝试。"
            "错误详情已经记录到系统日志中。"
        )

        return None


# 设置网页基本信息
st.set_page_config(
    page_title="AI客服工单智能体",
    page_icon="🤖",
    layout="wide",
)


# 初始化数据库
# 如果数据库或工单表不存在，会自动创建
init_database()


# 网页标题
st.title("🤖 AI客服工单智能体平台")

# 显示页面重新运行前保存的成功提示
if "operation_message" in st.session_state:
    st.success(st.session_state.pop("operation_message"))

st.caption("当前版本：V6 Agent工具调用版")

st.info(
    "当前版本已经接入SQLite数据库、客服知识库、"
    "通义千问大模型和Agent业务工具。"
    "系统可以自动分析工单、检索知识库，"
    "并根据客户问题自主调用订单、物流、退款"
    "或账号查询工具。"
)


# =========================
# 一、提交新工单
# =========================
st.subheader("📝 提交新工单")

with st.form("ticket_form", clear_on_submit=True):

    customer_name = st.text_input(
        "客户名称",
        placeholder="请输入客户姓名",
    )

    phone_number = st.text_input(
        "联系电话",
        placeholder="请输入手机号码或其他联系电话",
    )

    customer_question = st.text_area(
        "客户问题",
        placeholder="请详细描述遇到的问题",
        height=120,
    )

    category = st.selectbox(
        "问题类别",
        [
            "账号问题",
            "支付问题",
            "物流问题",
            "产品问题",
            "售后问题",
            "投诉建议",
            "其他问题",
        ],
    )

    urgency = st.radio(
        "紧急程度",
        [
            "普通",
            "紧急",
            "非常紧急",
        ],
        horizontal=True,
    )

    submitted = st.form_submit_button(
        "提交工单",
        use_container_width=True,
    )


# 点击提交按钮后执行
if submitted:

    # 去掉输入内容两边多余的空格
    customer_name = customer_name.strip()
    phone_number = phone_number.strip()
    customer_question = customer_question.strip()

    # 检查必填内容
    if not customer_name:
        st.error("客户名称不能为空。")

    elif not phone_number:
        st.error("联系电话不能为空。")

    elif not customer_question:
        st.error("客户问题不能为空。")

    else:
        # 使用智能分析模块分析客户问题
        analysis_result = safely_analyze_ticket(
            customer_question=customer_question,
            phone_number=phone_number,
            loading_text=(
                "正在分析工单并调用相关业务工具，"
                "请稍候……"
            ),
        )

        if analysis_result is None:
            st.stop()

        # 读取自动分析结果
        ai_category = analysis_result["category"]
        ai_urgency = analysis_result["urgency"]
        ai_sentiment = analysis_result["sentiment"]

        ai_reply_suggestion = analysis_result[
            "reply_suggestion"
        ]

        ai_knowledge_title = analysis_result[
            "knowledge_title"
        ]

        ai_knowledge_answer = analysis_result[
            "knowledge_answer"
        ]   

        ai_problem_summary = analysis_result[
            "summary"
        ]

        ai_analysis_source = analysis_result[
            "analysis_source"
        ]

        ai_llm_error = analysis_result[
            "llm_error"
        ]

        # 读取Agent执行结果
        ai_agent_status = analysis_result.get(
            "agent_status",
            "",
        )

        ai_agent_tool_name = analysis_result.get(
            "agent_tool_name",
            "",
        )

        ai_agent_tool_arguments = analysis_result.get(
            "agent_tool_arguments",
            {},
        )

        ai_agent_tool_success = analysis_result.get(
            "agent_tool_success",
            False,
        )

        ai_agent_tool_message = analysis_result.get(
            "agent_tool_message",
            "",
        )

        ai_agent_tool_data = analysis_result.get(
            "agent_tool_data",
            {},
        )

        ai_agent_planning_reason = analysis_result.get(
            "agent_planning_reason",
            "",
        )

        ai_agent_missing_information = analysis_result.get(
            "agent_missing_information",
            "",
        )

        ai_agent_error = analysis_result.get(
            "agent_error",
            "",
        )

        # 使用自动判断的类别和紧急程度保存工单
        try:
            ticket_id = add_ticket(
                customer_name=customer_name,
                phone_number=phone_number,
                customer_question=customer_question,
                category=ai_category,
                urgency=ai_urgency,
                sentiment=ai_sentiment,
                reply_suggestion=ai_reply_suggestion,
                knowledge_title=ai_knowledge_title,
                knowledge_answer=ai_knowledge_answer,
                problem_summary=ai_problem_summary,
                analysis_source=ai_analysis_source,
                llm_error=ai_llm_error,

                agent_status=ai_agent_status,
                agent_tool_name=ai_agent_tool_name,
                agent_tool_arguments=(
                    ai_agent_tool_arguments
                ),
                agent_tool_success=(
                    ai_agent_tool_success
                ),
                agent_tool_message=(
                    ai_agent_tool_message
                ),
                agent_tool_data=ai_agent_tool_data,
                agent_planning_reason=(
                    ai_agent_planning_reason
                ),
                agent_missing_information=(
                    ai_agent_missing_information
                ),
                agent_error=ai_agent_error,
            )

        except Exception:
            logger.exception(
                "新工单写入数据库时发生异常。"
            )

            st.error(
                "工单分析已经完成，但保存到数据库时失败，"
                "请稍后重新提交。"
            )

            st.stop()

        # 显示智能分析结果
        st.info(
            f"智能分析结果："
            f"问题类别为【{ai_category}】，"
            f"紧急程度为【{ai_urgency}】，"
            f"客户情绪为【{ai_sentiment}】。"
        )

        st.caption(
            f"分析来源：{ai_analysis_source}"
        )

        if ai_problem_summary:
            st.write(
                f"**问题摘要：**{ai_problem_summary}"
            )

        if (
            ai_analysis_source == "本地规则兜底"
            and ai_llm_error
        ):
            st.warning(
                "大模型本次调用失败，"
                "系统已经自动使用本地规则完成分析。"
            )

        st.subheader("🤖 智能回复建议")

        st.text_area(
            "客服可以复制或修改以下回复内容",
            value=ai_reply_suggestion,
            height=150,
        )

        st.success(
            f"工单 T{ticket_id:04d} 提交成功，"
            "数据已经保存到SQLite数据库。"
        )


st.divider()


# =========================
# 二、工单数据统计
# =========================
tickets = get_all_tickets()

st.subheader("📊 工单概览")

total_count = len(tickets)

pending_count = sum(
    ticket["处理状态"] == "待处理"
    for ticket in tickets
)

processing_count = sum(
    ticket["处理状态"] == "处理中"
    for ticket in tickets
)

completed_count = sum(
    ticket["处理状态"] == "已完成"
    for ticket in tickets
)


col1, col2, col3, col4 = st.columns(4)

col1.metric("全部工单", total_count)
col2.metric("待处理", pending_count)
col3.metric("处理中", processing_count)
col4.metric("已完成", completed_count)

# =========================
# 智能分析数据统计
# =========================

# 统计负面情绪工单
negative_count = sum(
    ticket.get("客户情绪") == "负面"
    for ticket in tickets
)

# “紧急”和“非常紧急”都计入紧急工单
urgent_count = sum(
    ticket.get("紧急程度") in [
        "紧急",
        "非常紧急",
    ]
    for ticket in tickets
)

# 统计已经生成智能回复建议的工单
ai_reply_count = sum(
    bool(
        ticket.get(
            "智能回复建议",
            "",
        ).strip()
    )
    for ticket in tickets
)

# 计算工单完成率
if total_count > 0:
    completion_rate = (
        completed_count / total_count * 100
    )
else:
    completion_rate = 0


st.markdown("#### 🤖 智能分析概览")

ai_col1, ai_col2, ai_col3, ai_col4 = st.columns(4)

ai_col1.metric(
    "负面情绪工单",
    negative_count,
)

ai_col2.metric(
    "紧急及以上工单",
    urgent_count,
)

ai_col3.metric(
    "已生成智能回复",
    ai_reply_count,
)

ai_col4.metric(
    "工单完成率",
    f"{completion_rate:.1f}%",
)

st.markdown("#### 📊 智能分析分布")

chart_col1, chart_col2 = st.columns(2)

# 统计不同问题类别的工单数量
category_names = [
    "账号问题",
    "支付问题",
    "物流问题",
    "产品问题",
    "售后问题",
    "投诉建议",
    "其他问题",
]

category_data = []

for category_name in category_names:
    category_count = sum(
        ticket.get("问题类别") == category_name
        for ticket in tickets
    )

    category_data.append(
        {
            "问题类别": category_name,
            "工单数量": category_count,
        }
    )

category_dataframe = pd.DataFrame(
    category_data
)

with chart_col1:
    st.caption("各问题类别工单数量")

    if total_count == 0:
        st.info("暂无工单数据。")
    else:
        st.bar_chart(
            category_dataframe,
            x="问题类别",
            y="工单数量",
        )

# 统计不同客户情绪的工单数量
sentiment_names = [
    "正面",
    "中性",
    "负面",
]

sentiment_data = []

for sentiment_name in sentiment_names:
    sentiment_count = sum(
        ticket.get("客户情绪") == sentiment_name
        for ticket in tickets
    )

    sentiment_data.append(
        {
            "客户情绪": sentiment_name,
            "工单数量": sentiment_count,
        }
    )

sentiment_dataframe = pd.DataFrame(
    sentiment_data
)

with chart_col2:
    st.caption("客户情绪分布")

    if total_count == 0:
        st.info("暂无工单数据。")
    else:
        st.bar_chart(
            sentiment_dataframe,
            x="客户情绪",
            y="工单数量",
        )

st.divider()


# =========================
# 三、显示全部工单
# =========================
st.subheader("📋 工单列表")

if not tickets:
    st.info("当前还没有工单，请先提交一条工单。")

else:
    
    keyword = st.text_input(
    "搜索工单",
    placeholder="输入客户名称、联系电话或客户问题关键词",
    )
    # 创建两列筛选区域
    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        status_filter = st.selectbox(
            "按处理状态筛选",
            [
                "全部状态",
                "待处理",
                "处理中",
                "已完成",
            ],
        )

    with filter_col2:
        category_filter = st.selectbox(
            "按问题类别筛选",
            [
                "全部类别",
                "账号问题",
                "支付问题",
                "物流问题",
                "产品问题",
                "售后问题",
                "投诉建议",
                "其他问题",
            ],
        )

    # 将筛选条件交给数据库查询
    filtered_tickets = get_filtered_tickets(
    status_filter=status_filter,
    category_filter=category_filter,
    keyword=keyword,
    )

    st.caption(
        f"当前显示 {len(filtered_tickets)} 条工单，"
        f"数据库中共有 {len(tickets)} 条工单。"
    )

    # 数据库ID只在程序内部使用，不需要直接展示给用户
    display_tickets = []

    for ticket in filtered_tickets:
        display_ticket = {
            "工单编号": ticket["工单编号"],
            "客户名称": ticket["客户名称"],
            "联系电话": ticket["联系电话"],
            "客户问题": ticket["客户问题"],
            "问题类别": ticket["问题类别"],
            "紧急程度": ticket["紧急程度"],
            "客户情绪": ticket["客户情绪"],
            "处理状态": ticket["处理状态"],
            "处理人": ticket["处理人"] or "暂未分配",
            "处理备注": ticket["处理备注"],
            "最终回复": ticket["最终回复"] or "暂未填写",
            "创建时间": ticket["创建时间"],
        }

        display_tickets.append(display_ticket)

    if not display_tickets:
        st.warning("没有找到符合当前筛选条件的工单。")

    else:
        st.dataframe(
        display_tickets,
        use_container_width=True,
        hide_index=True,
        )
        # 把当前筛选结果转换为CSV数据
        csv_data = convert_tickets_to_csv(display_tickets)

        # 创建CSV下载按钮
        st.download_button(
            label="⬇️ 导出当前筛选结果",
            data=csv_data,
            file_name="客服工单数据.csv",
            mime="text/csv",
            use_container_width=True,
        )

st.divider()

# =========================
# 四、查看工单详情
# =========================
st.subheader("🔎 查看工单详情")

if not tickets:
    st.info("当前没有可以查看的工单。")

else:
    # 建立“网页选项文字”和“完整工单字典”的对应关系
    detail_ticket_options = {}

    for ticket in tickets:
        option_text = (
            f"{ticket['工单编号']} | "
            f"{ticket['客户名称']} | "
            f"{ticket['处理状态']}"
        )

        detail_ticket_options[option_text] = ticket

    # 用户选择需要查看的工单
    selected_detail_option = st.selectbox(
        "选择需要查看的工单",
        list(detail_ticket_options.keys()),
        key="detail_ticket_selectbox",
    )

    # 根据选择结果，取得完整工单字典
    selected_detail_ticket = detail_ticket_options[
        selected_detail_option
    ]

    # 第一行信息
    detail_col1, detail_col2, detail_col3 = st.columns(3)

    with detail_col1:
        st.caption("工单编号")
        st.write(selected_detail_ticket["工单编号"])

    with detail_col2:
        st.caption("客户名称")
        st.write(selected_detail_ticket["客户名称"])

    with detail_col3:
        st.caption("联系电话")
        st.write(selected_detail_ticket["联系电话"])

    # 第二行信息
    # 第二行信息
    detail_col4, detail_col5, detail_col6, detail_col7 = st.columns(4)

    with detail_col4:
        st.caption("问题类别")
        st.write(selected_detail_ticket["问题类别"])

    with detail_col5:
        st.caption("紧急程度")
        st.write(selected_detail_ticket["紧急程度"])

    with detail_col6:
        st.caption("客户情绪")
        st.write(selected_detail_ticket["客户情绪"])

    with detail_col7:
        st.caption("处理状态")
        st.write(selected_detail_ticket["处理状态"])

    # 单独显示较长的客户问题
    st.caption("客户问题")
    st.info(selected_detail_ticket["客户问题"])

    # =========================
# 大模型分析信息
# =========================
    st.markdown("#### 🧠 大模型分析")

    problem_summary = selected_detail_ticket.get(
        "问题摘要",
        "",
    )

    analysis_source = selected_detail_ticket.get(
        "分析来源",
        "",
    )

    llm_error = selected_detail_ticket.get(
        "大模型错误",
        "",
    )

    # 显示问题摘要
    st.caption("问题摘要")

    if problem_summary:
        st.info(problem_summary)
    else:
        st.info("这条工单暂时没有问题摘要。")

    # 显示本次分析使用的方式
    st.caption("分析来源")

    if analysis_source == "通义千问大模型":
        st.success("通义千问大模型")

    elif analysis_source == "本地规则兜底":
        st.warning("本地规则兜底")

    else:
        st.info("暂无分析来源记录。")

    # 只有大模型调用失败时才显示错误
    if llm_error:
        with st.expander("查看大模型调用错误"):
            st.code(llm_error)

    st.caption("创建时间")
    st.write(selected_detail_ticket["创建时间"])

    st.caption("处理人")
    st.write(
        selected_detail_ticket["处理人"]
        or "暂未分配"
    )

    st.caption("处理备注")

    if selected_detail_ticket["处理备注"]:
        st.info(selected_detail_ticket["处理备注"])
    else:
        st.info("暂无处理备注。")


    # =========================
    # 知识库检索结果
    # =========================
    st.markdown("#### 📚 知识库参考")

    knowledge_title = selected_detail_ticket.get(
        "知识库标题",
        "",
    )

    knowledge_answer = selected_detail_ticket.get(
        "知识库答案",
        "",
    )

    # 成功匹配到知识库内容
    if (
        knowledge_title
        and knowledge_title != "暂无相关知识"
    ):
        st.caption("匹配知识标题")
        st.success(knowledge_title)

        st.caption("标准处理方案")
        st.info(knowledge_answer)

    # 没有匹配到知识库内容
    else:
        st.info(
            "当前工单暂时没有匹配到相关知识，"
            "可以点击下方的“重新进行智能分析”按钮再次检索。"
        )


    # =========================
    # Agent执行记录
    # =========================
    st.markdown("#### 🛠️ Agent执行记录")

    agent_status = selected_detail_ticket.get(
        "Agent状态",
        "",
    )

    agent_tool_name = selected_detail_ticket.get(
        "Agent工具名称",
        "",
    )

    agent_tool_arguments = selected_detail_ticket.get(
        "Agent工具参数",
        {},
    )

    agent_tool_success = selected_detail_ticket.get(
        "Agent工具执行成功",
        False,
    )

    agent_tool_message = selected_detail_ticket.get(
        "Agent工具说明",
        "",
    )

    agent_tool_data = selected_detail_ticket.get(
        "Agent工具数据",
        {},
    )

    agent_planning_reason = selected_detail_ticket.get(
        "Agent规划原因",
        "",
    )

    agent_missing_information = selected_detail_ticket.get(
        "Agent缺少信息",
        "",
    )

    agent_error = selected_detail_ticket.get(
        "Agent错误",
        "",
    )

    # 将英文工具名称转换成中文名称
    tool_name_map = {
        "query_order": "订单查询工具",
        "query_logistics": "物流查询工具",
        "query_refund": "退款查询工具",
        "query_account": "账号查询工具",
    }

    tool_display_name = tool_name_map.get(
        agent_tool_name,
        "未调用工具",
    )

    # 旧工单可能没有Agent记录
    if not agent_status:
        st.info(
            "这条工单暂时没有Agent执行记录，"
            "可以点击下方的“重新进行智能分析”按钮生成记录。"
        )

    else:
        # 根据执行状态显示不同提示
        if agent_status == "工具执行成功":
            st.success(
                f"Agent状态：{agent_status}"
            )

        elif agent_status == "无需调用工具":
            st.info(
                f"Agent状态：{agent_status}"
            )

        elif agent_status == "等待补充信息":
            st.warning(
                f"Agent状态：{agent_status}"
            )

        else:
            st.error(
                f"Agent状态：{agent_status}"
            )

        agent_col1, agent_col2 = st.columns(2)

        with agent_col1:
            st.caption("调用工具")
            st.write(tool_display_name)

        with agent_col2:
            st.caption("工具执行结果")

            if agent_tool_name:
                if agent_tool_success:
                    st.write("执行成功")
                else:
                    st.write("执行失败")
            else:
                st.write("未执行工具")

        # 显示工具规划原因
        if agent_planning_reason:
            st.caption("Agent规划原因")
            st.info(agent_planning_reason)

        # 显示工具参数
        if agent_tool_arguments:
            st.caption("工具调用参数")
            st.json(agent_tool_arguments)

        # 显示工具执行说明
        if agent_tool_message:
            st.caption("工具执行说明")
            st.write(agent_tool_message)

        # 显示工具返回数据
        if agent_tool_data:
            st.caption("工具返回数据")
            st.json(agent_tool_data)

        # 缺少必要信息时进行提示
        if agent_missing_information:
            st.warning(
                f"需要客户补充："
                f"{agent_missing_information}"
            )

        # Agent异常时显示详细错误
        if agent_error:
            with st.expander("查看Agent错误信息"):
                st.code(agent_error)


    st.caption("🤖 智能回复建议")

    if selected_detail_ticket["智能回复建议"]:
        st.text_area(
            "系统根据工单内容生成的回复",
            value=selected_detail_ticket["智能回复建议"],
            height=160,
            disabled=True,
            key=(
                f"detail_reply_"
                f"{selected_detail_ticket['数据库ID']}"
            ),
        )
    else:
        st.info(
            "这条工单暂时没有智能回复建议。"
            "请确认数据库查询代码已经读取该字段，"
            "或者重新提交一条新工单进行测试。"
        )

        # 对当前工单重新进行智能分析
    if st.button(
        "🔄 重新进行智能分析",
        key=(
            f"reanalyze_ticket_"
            f"{selected_detail_ticket['数据库ID']}"
        ),
        use_container_width=True,
    ):
        # 重新分析客户问题
        new_analysis_result = safely_analyze_ticket(
            customer_question=(
                selected_detail_ticket["客户问题"]
            ),
            phone_number=(
                selected_detail_ticket["联系电话"]
            ),
            loading_text=(
                "正在重新分析工单并执行Agent流程，"
                "请稍候……"
            ),
        )

        if new_analysis_result is None:
            st.stop()

        # 更新数据库中的分析结果
        update_success = update_ticket_ai_analysis(
            ticket_id=selected_detail_ticket["数据库ID"],
            category=new_analysis_result["category"],
            urgency=new_analysis_result["urgency"],
            sentiment=new_analysis_result["sentiment"],
            reply_suggestion=(
                new_analysis_result["reply_suggestion"]
            ),
            knowledge_title=(
                new_analysis_result["knowledge_title"]
            ),
            knowledge_answer=(
                new_analysis_result["knowledge_answer"]
            ),
            problem_summary=(
                new_analysis_result["summary"]
            ),
            analysis_source=(
                new_analysis_result["analysis_source"]
            ),
            llm_error=(
                new_analysis_result["llm_error"]
            ),

            # Agent执行结果
            agent_status=new_analysis_result.get(
                "agent_status",
                "",
            ),
            agent_tool_name=new_analysis_result.get(
                "agent_tool_name",
                "",
            ),
            agent_tool_arguments=new_analysis_result.get(
                "agent_tool_arguments",
                {},
            ),
            agent_tool_success=new_analysis_result.get(
                "agent_tool_success",
                False,
            ),
            agent_tool_message=new_analysis_result.get(
                "agent_tool_message",
                "",
            ),
            agent_tool_data=new_analysis_result.get(
                "agent_tool_data",
                {},
            ),
            agent_planning_reason=new_analysis_result.get(
                "agent_planning_reason",
                "",
            ),
            agent_missing_information=new_analysis_result.get(
                "agent_missing_information",
                "",
            ),
            agent_error=new_analysis_result.get(
                "agent_error",
                "",
            ),
        )

        if update_success:
            st.session_state.operation_message = (
                f"工单 "
                f"{selected_detail_ticket['工单编号']} "
            f"已重新完成智能分析。"
            )

            st.rerun()

        else:
            logger.error(
                "重新分析结果写入数据库失败，工单ID：%s",
                selected_detail_ticket["数据库ID"],
            )

            st.error(
                "重新分析已经完成，"
                "但更新数据库时失败。"
            )


    st.caption("✉️ 客服最终回复")

    # 已经保存过最终回复时，显示最终回复
    # 还没有保存时，默认使用AI回复建议作为初始内容
    default_final_reply = (
        selected_detail_ticket["最终回复"]
        or selected_detail_ticket["智能回复建议"]
    )

    with st.form(
        f"final_reply_form_"
        f"{selected_detail_ticket['数据库ID']}"
    ):
        final_reply = st.text_area(
            "请检查并修改回复内容",
            value=default_final_reply,
            height=180,
        )

        reply_button_col1, reply_button_col2 = st.columns(2)

        with reply_button_col1:
            final_reply_submitted = st.form_submit_button(
                "仅保存最终回复",
                use_container_width=True,
            )

        with reply_button_col2:
            complete_ticket_submitted = (
                st.form_submit_button(
                    "保存并完成工单",
                    type="primary",
                    use_container_width=True,
                )
            )

    if final_reply_submitted:
        final_reply = final_reply.strip()

        if not final_reply:
            st.error("客服最终回复不能为空。")

        else:
            update_success = update_ticket_final_reply(
                ticket_id=selected_detail_ticket["数据库ID"],
                final_reply=final_reply,
            )

            if update_success:
                st.session_state.operation_message = (
                    f"工单 "
                    f"{selected_detail_ticket['工单编号']} "
                    f"的最终回复已保存。"
                )

                st.rerun()

            else:
                st.error(
                    "保存失败，没有找到对应工单。"
                )

    if complete_ticket_submitted:
        final_reply = final_reply.strip()

        if not final_reply:
            st.error(
                "客服最终回复不能为空，"
                "填写回复后才能完成工单。"
            )

        else:
            complete_success = complete_ticket_with_reply(
                ticket_id=selected_detail_ticket["数据库ID"],
                final_reply=final_reply,
            )

            if complete_success:
                st.session_state.operation_message = (
                    f"工单 "
                    f"{selected_detail_ticket['工单编号']} "
                    f"的最终回复已保存，"
                    f"工单状态已更新为“已完成”。"
                )

                st.rerun()

            else:
                st.error(
                    "操作失败，没有找到对应工单。"
                )




    st.divider()

# =========================
# 五、编辑工单信息
# =========================
st.subheader("✏️ 编辑工单信息")

if not tickets:
    st.warning("当前没有可以编辑的工单。")

else:
    # 建立选择框文字和完整工单数据之间的对应关系
    edit_ticket_options = {}

    for ticket in tickets:
        option_text = (
            f"{ticket['工单编号']} | "
            f"{ticket['客户名称']} | "
            f"{ticket['问题类别']}"
        )

        edit_ticket_options[option_text] = ticket

    selected_edit_option = st.selectbox(
        "选择需要编辑的工单",
        list(edit_ticket_options.keys()),
        key="edit_ticket_selectbox",
    )

    selected_edit_ticket = edit_ticket_options[
        selected_edit_option
    ]

    selected_edit_ticket_id = selected_edit_ticket[
        "数据库ID"
    ]

    category_options = [
        "账号问题",
        "支付问题",
        "物流问题",
        "产品问题",
        "售后问题",
        "投诉建议",
        "其他问题",
    ]

    urgency_options = [
        "普通",
        "紧急",
        "非常紧急",
    ]

    # 找到当前类别在选项列表中的位置
    if selected_edit_ticket["问题类别"] in category_options:
        category_index = category_options.index(
            selected_edit_ticket["问题类别"]
        )
    else:
        category_index = 0

    # 找到当前紧急程度在选项列表中的位置
    if selected_edit_ticket["紧急程度"] in urgency_options:
        urgency_index = urgency_options.index(
            selected_edit_ticket["紧急程度"]
        )
    else:
        urgency_index = 0

    # 使用表单，填写过程中不会反复提交
    with st.form(
        f"edit_ticket_form_{selected_edit_ticket_id}"
    ):
        edited_customer_name = st.text_input(
            "客户名称",
            value=selected_edit_ticket["客户名称"],
        )

        edited_phone_number = st.text_input(
            "联系电话",
            value=selected_edit_ticket["联系电话"],
        )

        edited_customer_question = st.text_area(
            "客户问题",
            value=selected_edit_ticket["客户问题"],
            height=120,
        )

        edited_category = st.selectbox(
            "问题类别",
            category_options,
            index=category_index,
        )

        edited_urgency = st.radio(
            "紧急程度",
            urgency_options,
            index=urgency_index,
            horizontal=True,
        )

        edit_submitted = st.form_submit_button(
            "保存修改",
            use_container_width=True,
        )

    # 点击保存修改后执行
    if edit_submitted:
        edited_customer_name = edited_customer_name.strip()
        edited_phone_number = edited_phone_number.strip()
        edited_customer_question = (
            edited_customer_question.strip()
        )

        if not edited_customer_name:
            st.error("客户名称不能为空。")

        elif not edited_phone_number:
            st.error("联系电话不能为空。")

        elif not edited_customer_question:
            st.error("客户问题不能为空。")

        else:
            update_success = update_ticket_information(
                ticket_id=selected_edit_ticket_id,
                customer_name=edited_customer_name,
                phone_number=edited_phone_number,
                customer_question=edited_customer_question,
                category=edited_category,
                urgency=edited_urgency,
            )

            if update_success:
                st.session_state.operation_message = (
                    f"工单 "
                    f"{selected_edit_ticket['工单编号']} "
                    f"的信息已更新。"
                )

                st.rerun()

            else:
                st.error(
                    "修改失败，没有找到对应工单。"
                )


# =========================
#六、更新工单状态
# =========================
st.subheader("🔄 更新工单状态")

if not tickets:
    st.warning("当前没有可以更新的工单。")

else:
    # 建立网页选项与数据库ID之间的对应关系
    ticket_options = {}

    for ticket in tickets:
        option_text = (
            f"{ticket['工单编号']} | "
            f"{ticket['客户名称']} | "
            f"{ticket['处理状态']}"
        )

        ticket_options[option_text] = ticket["数据库ID"]

    selected_ticket = st.selectbox(
        "选择需要修改的工单",
        list(ticket_options.keys()),
    )

    new_status = st.selectbox(
        "选择新的处理状态",
        [
            "待处理",
            "处理中",
            "已完成",
        ],
    )

    if st.button(
        "确认更新状态",
        use_container_width=True,
    ):
        selected_ticket_id = ticket_options[selected_ticket]

        update_ticket_status(
            ticket_id=selected_ticket_id,
            new_status=new_status,
        )

        st.success("工单状态更新成功。")

        # 重新运行页面，立即显示最新数据
        st.rerun()
st.divider()





# =========================
# 七、填写处理记录
# =========================
st.subheader("👤 填写处理记录")

if not tickets:
    st.warning("当前没有可以填写处理记录的工单。")

else:
    processing_ticket_options = {}

    for ticket in tickets:
        option_text = (
            f"{ticket['工单编号']} | "
            f"{ticket['客户名称']} | "
            f"{ticket['处理状态']}"
        )

        processing_ticket_options[option_text] = ticket

    selected_processing_option = st.selectbox(
        "选择需要填写处理记录的工单",
        list(processing_ticket_options.keys()),
        key="processing_ticket_selectbox",
    )

    selected_processing_ticket = processing_ticket_options[
        selected_processing_option
    ]

    selected_processing_ticket_id = selected_processing_ticket[
        "数据库ID"
    ]

    with st.form(
        f"processing_form_{selected_processing_ticket_id}"
    ):
        handler = st.text_input(
            "处理人",
            value=selected_processing_ticket["处理人"],
            placeholder="请输入客服或处理人员姓名",
        )

        processing_note = st.text_area(
            "处理备注",
            value=selected_processing_ticket["处理备注"],
            placeholder="请填写处理过程、沟通结果或下一步计划",
            height=150,
        )

        processing_submitted = st.form_submit_button(
            "保存处理记录",
            use_container_width=True,
        )

    if processing_submitted:
        handler = handler.strip()
        processing_note = processing_note.strip()

        if not handler:
            st.error("处理人不能为空。")

        else:
            update_success = update_ticket_processing(
                ticket_id=selected_processing_ticket_id,
                handler=handler,
                processing_note=processing_note,
            )

            if update_success:
                st.session_state.operation_message = (
                    f"工单 "
                    f"{selected_processing_ticket['工单编号']} "
                    f"的处理记录已保存。"
                )

                st.rerun()

            else:
                st.error(
                    "保存失败，没有找到对应工单。"
                )


# =========================
# 八、删除工单
# =========================
st.subheader("🗑️ 删除工单")

if not tickets:
    st.warning("当前没有可以删除的工单。")

else:
    # 建立网页选项与数据库ID之间的对应关系
    delete_ticket_options = {}

    for ticket in tickets:
        option_text = (
            f"{ticket['工单编号']} | "
            f"{ticket['客户名称']} | "
            f"{ticket['客户问题']}"
        )

        delete_ticket_options[option_text] = ticket["数据库ID"]

    selected_delete_ticket = st.selectbox(
        "选择需要删除的工单",
        list(delete_ticket_options.keys()),
        key="delete_ticket_selectbox",
    )

    confirm_delete = st.checkbox(
        "我已确认删除这条工单，删除后无法恢复。",
        key="confirm_delete_checkbox",
    )

    if st.button(
        "确认删除工单",
        type="primary",
        disabled=not confirm_delete,
        use_container_width=True,
    ):
        selected_delete_ticket_id = delete_ticket_options[
            selected_delete_ticket
        ]

        delete_success = delete_ticket(
            ticket_id=selected_delete_ticket_id,
        )

        if delete_success:
            st.session_state.operation_message = (
                f"工单 T{selected_delete_ticket_id:04d} 已删除。"
            )

            st.rerun()

        else:
            st.error("删除失败，没有找到对应工单。")