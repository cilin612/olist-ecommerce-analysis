# Olist 电商经营与履约分析

> 个人项目（参考开源实现并二次开发）：使用 MySQL + SQL + Python + Streamlit 分析 Olist 约 10 万笔订单，回答经营与履约问题。

## 1. 背景

Olist 是巴西电商平台。本项目关注两个问题：

1. 平台的月度 GMV、订单量、客单价如何变化？哪些品类贡献最多营收？
2. 哪些州的延迟配送率更高？延迟配送与用户评价分有什么关系？

## 2. 数据

- 来源：Kaggle Olist Brazilian E-Commerce Public Dataset（2016—2018，9 张表）
- 订单量表：orders、order_items、customers、products、sellers、payments、reviews、translation、geolocation
- 数据不随本仓库分发；请从 Kaggle 下载后导入 MySQL。

## 3. 指标口径

- 有效订单：`order_status = 'delivered'`
- GMV：`SUM(order_items.price + order_items.freight_value)`
- 订单量：`COUNT(DISTINCT order_id)`
- 客单价 AOV：GMV / 订单量
- 品类营收：`SUM(order_items.price)`，不含运费
- 延迟订单：`order_delivered_customer_date > order_estimated_delivery_date`
- 评价分：先按 `order_id` 聚合 `AVG(review_score)`，再比较准时/延迟订单

## 4. 主要发现

- 有效订单：96,478 单；GMV 约 R$15.42M；客单价 R$159.83。
- 营收最高的品类：health_beauty（R$2,466,263.44）、watches_gifts（R$2,332,353.96）、bed_bath_table（R$2,046,869.52）。
- 延迟订单 7,661 单，平均评价 **2.57**；准时订单 88,163 单，平均评价 **4.29**。
- 延迟率最高的州：AL 23.93%、MA 19.67%、PI 15.97%；SP 为 5.89%。
- 月度 GMV 在 2017-11 达到峰值约 R$1.15M，之后有明显波动。

## 5. 业务建议

- 优先改善 AL、MA 等延迟率较高地区的物流和承诺时效，减少延迟带来的差评。
- 对 health_beauty、watches_gifts、bed_bath_table 等头部品类做好库存和营销资源配置。
- 把延迟率和“延迟/准时评价差”作为月度监控指标。

## 6. 我的工作与参考

- 参考：tejassainids/olist-ecommerce-sql-python-analysis（MIT；参考其 MySQL 导入流程和 SQL 结构）
- 我的增量：重写 4 条业务 SQL；完成订单级去重与延迟口径；新增延迟—评价分析；开发 2 个 tab 的 Streamlit 看板；撰写 README。
- 数据许可：Olist 数据集为 CC BY-NC-SA 4.0；本项目代码建议采用 MIT。

## 7. 如何复现
> 数据导入参考 tejassainids/olist-ecommerce-sql-python-analysis 的 notebooks/01_import_mysql.ipynb，将 Kaggle 下载的 CSV 导入 MySQL。
```bash
pip install -r requirements.txt
# 复制 .env.example 为 .env，填写 MySQL 连接信息
streamlit run app.py
```

## 8. 局限

- 数据为 2016—2018 年历史数据，不能代表当前经营情况。
- 观察数据只能说明相关关系，不能证明因果。
- 没有营销成本、利润、库存数据。
- 延迟定义依赖平台承诺的预计送达时间。
