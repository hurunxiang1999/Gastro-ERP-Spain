import streamlit as st
import pandas as pd
import plotly.express as px
import uuid
import time
from datetime import datetime

# ==========================================
# 0. 系统配置
# ==========================================
st.set_page_config(layout="wide", page_title="Gastro-ERP Ultimate", page_icon="🇪🇸")

# 初始化 Session State (用于存储今日销售记录)
if 'orders' not in st.session_state:
    st.session_state.orders = []  # 存储每一笔订单
if 'menu_db' not in st.session_state:
    # 预设菜单数据库 (可修改)
    st.session_state.menu_db = {
        "Paella (海鲜饭)": {"cost": 3.80, "price": 12.00, "category": "主菜"},
        "Cerveza (啤酒)": {"cost": 0.45, "price": 2.50, "category": "酒水"},
        "Agua (矿泉水)": {"cost": 0.20, "price": 1.80, "category": "酒水"},
        "Bravas (辣土豆)": {"cost": 0.90, "price": 5.50, "category": "Tapas"},
        "Entrecot (牛排)": {"cost": 6.50, "price": 18.00, "category": "主菜"},
        "Café (咖啡)": {"cost": 0.15, "price": 1.50, "category": "酒水"}
    }

# 模拟用户
USERS = {"demo": "123456"}

# ==========================================
# 1. 核心逻辑引擎
# ==========================================
class RestaurantEngine:
    def get_market_prices(self):
        """模拟比价数据"""
        return pd.DataFrame([
            {"食材": "Aceite Oliva", "Mercadona": 9.50, "Makro": 8.20},
            {"食材": "Arroz Bomba", "Mercadona": 1.90, "Makro": 1.60},
            {"食材": "Pollo", "Mercadona": 4.20, "Makro": 3.80}
        ])

    def add_sale(self, item_name):
        """记录一笔销售"""
        item_data = st.session_state.menu_db[item_name]
        record = {
            "Time": datetime.now().strftime("%H:%M:%S"),
            "Item": item_name,
            "Cost": item_data['cost'],
            "Price": item_data['price'],
            "Profit": item_data['price'] / 1.1 - item_data['cost'], # 扣除IVA后估算
            "Category": item_data['category']
        }
        st.session_state.orders.append(record)
        return True

    def generate_ticketbai(self, amount):
        """模拟税务合规"""
        fake_hash = str(uuid.uuid4()).replace("-", "")[:20].upper()
        return f"TBAI-{fake_hash}", amount

# ==========================================
# 2. 登录模块
# ==========================================
def check_login():
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if not st.session_state.logged_in:
        c1, c2, c3 = st.columns([1,1,1])
        with c2:
            st.title("🔐 Gastro-ERP")
            st.caption("西班牙餐饮全流程管理系统")
            if st.button("🚀 进入演示系统"):
                st.session_state.logged_in = True
                st.rerun()
        return False
    return True

# ==========================================
# 3. 主程序
# ==========================================
if check_login():
    engine = RestaurantEngine()
    
    # 侧边栏：今日实时状态
    with st.sidebar:
        st.header("🏢 今日概况 (Today)")
        
        # 实时计算今日业绩
        if st.session_state.orders:
            df_sales = pd.DataFrame(st.session_state.orders)
            total_sales = df_sales['Price'].sum()
            count = len(df_sales)
        else:
            total_sales = 0.0
            count = 0
            
        st.metric("今日营业额", f"{total_sales:.2f} €")
        st.metric("成交单数", f"{count} 单")
        
        st.markdown("---")
        st.success("📡 TicketBAI: 在线")
        
        if st.button("清空今日数据 (Reset)"):
            st.session_state.orders = []
            st.rerun()

    st.title("Gastro-ERP Ultimate 🇪🇸")
    
    # --- 五大核心模块 ---
    # 新增了 "菜品定义" 和 "前台收银" 和 "财务报表"
    tabs = st.tabs(["🛒 1. 市场比价", "📝 2. 菜品成本录入", "🖥️ 3. 前台收银 (POS)", "💰 4. 财务利润报表", "⚖️ 5. 税务合规"])

    # === Tab 1: 市场比价 (保持不变) ===
    with tabs[0]:
        st.subheader("今日市场进货雷达")
        df_m = engine.get_market_prices()
        st.dataframe(df_m.style.highlight_min(axis=1, color='#d4edda', subset=["Mercadona", "Makro"]), use_container_width=True)
        st.info("💡 建议：今日去 **Makro** 进货可降低 15% 成本。")

    # === Tab 2: 菜品成本定义 (Escandallo) ===
    with tabs[1]:
        st.subheader("菜品配方与成本定义 (Digital Menu)")
        st.markdown("在这里定义您的菜单，系统会自动计算每道菜的利润空间。")
        
        c1, c2 = st.columns([1, 1])
        with c1:
            # 允许用户修改现有菜单
            selected_dish = st.selectbox("选择要调整的菜品", list(st.session_state.menu_db.keys()))
            current_info = st.session_state.menu_db[selected_dish]
            
            new_cost = st.number_input(f"【{selected_dish}】原材料成本 (€)", value=current_info['cost'], step=0.1)
            new_price = st.number_input(f"【{selected_dish}】菜单售价 (€)", value=current_info['price'], step=0.5)
            
            if st.button("💾 更新菜品数据"):
                st.session_state.menu_db[selected_dish]['cost'] = new_cost
                st.session_state.menu_db[selected_dish]['price'] = new_price
                st.success(f"已更新: 成本 {new_cost}€ / 售价 {new_price}€")
        
        with c2:
            # 展示当前利润分析
            net = new_price / 1.1
            margin = (net - new_cost) / net * 100
            st.metric("预估毛利率", f"{margin:.1f}%", delta="健康" if margin>60 else "过低")
            st.caption(f"说明：当您在【前台收银】点击销售此菜品时，系统将扣除 {new_cost}€ 的库存成本。")

    # === Tab 3: 前台收银 (POS System) ===
    with tabs[2]:
        st.subheader("🖥️ 模拟前台点单 (TPV Mode)")
        st.markdown("**模拟服务员操作：点击下方按钮即可录入销售。**")
        
        # 将菜单变成按钮网格
        menu_items = list(st.session_state.menu_db.items())
        
        # 分类展示：酒水
        st.markdown("#### 🍺 酒水饮料")
        cols = st.columns(4)
        for name, data in menu_items:
            if data['category'] == "酒水":
                with cols[0]: # 简单排列，实际可更复杂
                    if st.button(f"➕ {name.split(' ')[0]}\n{data['price']}€", key=name):
                        engine.add_sale(name)
                        st.toast(f"✅ 已售出: {name}")
        
        # 分类展示：主菜
        st.markdown("#### 🥘 主菜 & Tapas")
        cols2 = st.columns(4)
        i = 0
        for name, data in menu_items:
            if data['category'] != "酒水":
                with cols2[i % 4]:
                    if st.button(f"➕ {name.split(' ')[0]}\n{data['price']}€", key=name):
                        engine.add_sale(name)
                        st.toast(f"✅ 已售出: {name}")
                i += 1

        st.divider()
        st.caption("每点击一次按钮，系统后台会自动记录：时间、菜名、对应成本、售价。")

    # === Tab 4: 财务利润报表 (Report) ===
    with tabs[3]:
        st.subheader("💰 一键生成利润报表 (Daily P&L)")
        
        if not st.session_state.orders:
            st.warning("⚠️ 今日暂无销售记录。请先去【前台收银】卖几瓶水试试！")
        else:
            df_orders = pd.DataFrame(st.session_state.orders)
            
            # 1. 核心指标卡
            total_revenue = df_orders['Price'].sum()
            total_cogs = df_orders['Cost'].sum() # 销售成本
            total_gross_profit = total_revenue / 1.10 - total_cogs # 去税后毛利
            
            k1, k2, k3 = st.columns(3)
            k1.metric("今日总流水 (含税)", f"{total_revenue:.2f} €")
            k2.metric("总食材成本 (COGS)", f"{total_cogs:.2f} €", delta="- 支出", delta_color="inverse")
            k3.metric("今日纯毛利 (扣税后)", f"{total_gross_profit:.2f} €", delta="净赚")
            
            st.divider()
            
            # 2. 销售明细表
            c_left, c_right = st.columns([2, 1])
            with c_left:
                st.markdown("#### 🧾 销售流水单")
                st.dataframe(df_orders[['Time', 'Item', 'Price', 'Cost']], use_container_width=True)
            
            with c_right:
                st.markdown("#### 🥧 销量占比")
                fig = px.pie(df_orders, names='Item', title='今日热销商品')
                st.plotly_chart(fig, use_container_width=True)
            
            # 3. 导出按钮
            csv = df_orders.to_csv(index=False).encode('utf-8')
            st.download_button("📥 下载今日财务报表 (Excel)", csv, "daily_report.csv")

    # === Tab 5: 税务合规 (TicketBAI) ===
    with tabs[4]:
        st.subheader("⚖️ 实时税务申报")
        if st.session_state.orders:
            last_order = st.session_state.orders[-1]
            tbai_code, amt = engine.generate_ticketbai(last_order['Price'])
            
            st.success(f"最近一笔交易 ({last_order['Item']}) 已自动申报！")
            st.code(f"""
            [AEAT RESPONSE]
            ID: {tbai_code}
            Status: ACCEPTED
            Timestamp: {last_order['Time']}
            """, language="json")
        else:
            st.info("暂无交易需申报。")
