import streamlit as st

st.title("🏪 단계별 편의점 발주 시스템")
st.write("1단계에서 재고와 가격을 입력한 후, 하단의 '다음' 버튼을 누르면 발주 결과가 계산됩니다.")

# 1. 독립된 리스트 및 결과 보기 스위치(show_results) 초기화
if "product_list" not in st.session_state:
    st.session_state.product_list = ["과자", "콜라", "컵라면"]
if "stock_list" not in st.session_state:
    st.session_state.stock_list = [3, 12, 4]
if "price_list" not in st.session_state:
    st.session_state.price_list = [1000, 1500, 2000]
if "target_list" not in st.session_state:
    st.session_state.target_list = [10, 10, 15]
    
# [핵심] 결과를 보여줄지 말지 제어하는 Ture/False 스위치 변수
if "show_results" not in st.session_state:
    st.session_state.show_results = False 

# --- [1단계] 제품 등록 및 재고/가격 입력 섹션 ---
st.header("📝 1단계: 제품 정보 및 현재 재고 입력")

# 새로운 제품 추가 폼
with st.form("add_form", clear_on_submit=True):
    new_name = st.text_input("새로운 제품 추가 (선택사항)")
    if st.form_submit_button("제품 등록") and new_name:
        if new_name not in st.session_state.product_list:
            st.session_state.product_list.append(new_name)
            st.session_state.stock_list.append(0)
            st.session_state.price_list.append(0)
            st.session_state.target_list.append(10)
            st.session_state.show_results = False # 새 제품이 추가되면 결과창을 잠시 닫음
            st.rerun()

st.write("📋 현재 등록된 제품들의 정보를 수정하세요:")
# [반복문] 등록된 제품들을 화면에 입력창으로 띄우기
for i in range(len(st.session_state.product_list)):
    name = st.session_state.product_list[i]
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.session_state.price_list[i] = st.number_input(f"💵 {name} 단가", min_value=0, value=st.session_state.price_list[i], key=f"p_{i}")
    with col2:
        st.session_state.stock_list[i] = st.number_input(f"📦 {name} 현재고", min_value=0, value=st.session_state.stock_list[i], key=f"s_{i}")
    with col3:
        st.session_state.target_list[i] = st.number_input(f"🎯 {name} 목표고", min_value=0, value=st.session_state.target_list[i], key=f"t_{i}")

st.divider()

# --- [2단계] '다음' 버튼 배치 ---
# 사용자가 이 버튼을 누르면 스위치(show_results)를 True로 바꿉니다.
if st.button("➡️ 다음 (발주 결과 보기)", type="primary", use_container_width=True):
    st.session_state.show_results = True

# --- [3단계] 결과 출력 섹션 ---
# [조건문] show_results 스위치가 True일 때만 이 안의 코드가 실행되어 화면에 나타납니다.
if st.session_state.show_results:
    st.divider()
    st.header("📊 2단계: 실시간 발주 필요 물량 및 정산 리포트")
    
    total_order_cost = 0
    
    # [반복문] 인덱스 i를 활용해 상응하는 리스트들을 연결하여 계산
    for i in range(len(st.session_state.product_list)):
        name = st.session_state.product_list[i]
        stock = st.session_state.stock_list[i]
        price = st.session_state.price_list[i]
        target = st.session_state.target_list[i]
        
        # [조건문] 재고가 목표보다 부족한지 체크
        if stock < target:
            order_qty = target - stock
            order_price = order_qty * price
        else:
            order_qty = 0
            order_price = 0
            
        total_order_cost += order_price
        
        # 결과 출력
        if order_qty > 0:
            st.warning(f"**{name}**는 {order_qty}개 발주가 필요합니다. (비용: {order_price:,}원)")
        else:
            st.success(f"**{name}**는 현재 재고가 충분합니다.")
            
    # 최종 금액 출력
    st.metric(label="💵 총 발주 예상 금액", value=f"{total_order_cost:,} 원")
    
    # 다시 입력단계로 돌아가고 싶을 때 누르는 결과 닫기 버튼
    if st.button("❌ 결과 창 닫기"):
        st.session_state.show_results = False
        st.rerun()