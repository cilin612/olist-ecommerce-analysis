import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine

st.set_page_config(page_title="Olist 电商经营与履约分析", layout="wide")
load_dotenv()

engine = create_engine(
    f"mysql+mysqlconnector://{os.getenv('MYSQL_USER')}:"
    f"{os.getenv('MYSQL_PASSWORD')}@{os.getenv('MYSQL_HOST')}/"
    f"{os.getenv('MYSQL_DATABASE')}"
)

SQL_MONTHLY = """
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS gmv,
    ROUND(SUM(oi.price + oi.freight_value) / COUNT(DISTINCT o.order_id), 2) AS aov
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month;
"""

SQL_CATEGORY = """
SELECT
    COALESCE(t.product_category_name_english, p.product_category_name) AS category,
    ROUND(SUM(oi.price), 2) AS revenue,
    COUNT(*) AS items_sold
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
LEFT JOIN translation t ON t.product_category_name = p.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY category
ORDER BY revenue DESC
LIMIT 10;
"""

SQL_LATE_RATE = """
SELECT
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(
        100 * AVG(
            CASE
                WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1
                ELSE 0
            END
        ), 2
    ) AS late_rate
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL
GROUP BY c.customer_state
HAVING COUNT(DISTINCT o.order_id) >= 100
ORDER BY late_rate DESC;
"""

SQL_LATE_REVIEW = """
SELECT
    CASE
        WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 'Late'
        ELSE 'On time'
    END AS delivery_status,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(AVG(r.avg_review), 2) AS avg_review
FROM orders o
JOIN (
    SELECT order_id, AVG(review_score) AS avg_review
    FROM reviews
    GROUP BY order_id
) r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL
GROUP BY delivery_status;
"""

monthly = pd.read_sql(SQL_MONTHLY, engine)
category = pd.read_sql(SQL_CATEGORY, engine)
late_rate = pd.read_sql(SQL_LATE_RATE, engine)
late_review = pd.read_sql(SQL_LATE_REVIEW, engine)

st.title("Olist 电商经营与履约分析")
st.caption("数据来源：Kaggle Olist 公开数据；个人项目（参考开源实现并二次开发）")

tab1, tab2 = st.tabs(["经营总览", "履约体验"])

with tab1:
    st.subheader("月度 GMV、订单量与客单价")
    col1, col2, col3 = st.columns(3)
    col1.metric("总 GMV (R$)", f"{monthly['gmv'].sum():,.0f}")
    col2.metric("总订单", f"{monthly['orders'].sum():,.0f}")
    col3.metric(
        "平均客单价 (R$)",
        f"{monthly['gmv'].sum() / monthly['orders'].sum():,.2f}",
    )
    st.line_chart(monthly.set_index("month")[["gmv"]])

    st.subheader("营收 Top 10 品类")
    st.bar_chart(category.set_index("category")["revenue"])
    st.dataframe(category, use_container_width=True)

with tab2:
    st.subheader("各州延迟配送率")
    st.bar_chart(late_rate.set_index("customer_state")["late_rate"])
    st.dataframe(late_rate, use_container_width=True)

    st.subheader("延迟配送与评价分")
    st.bar_chart(late_review.set_index("delivery_status")["avg_review"])
    st.dataframe(late_review, use_container_width=True)