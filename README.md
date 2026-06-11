import streamlit as st

st.title("🏪 제품별 맞춤형 발주 및 재고 관리 시스템")
st.write("등록된 제품의 가격과 재고를 직접 수정하면, 발주 수량과 총액이 실시간으로 계산됩니다.")

# 1. 4개의 독립된 리스트를 세션 스테이트로 초기화 (기본 예시 데이터 포함)
if "product_list" not in st.session_state:
    st.session_state.product_list = ["과자", "콜라", "컵라면"] # 제품명 리스트
if "stock_list" not in st.session_state:
    st.session_state.stock_list = [3, 12, 4]                 # 현재 재고 리스트
if "price_list" not in st.session_state:
    st.session_state.price_list = [1000, 1500, 2000]         # 가격 리스트
if "target_list" not in st.session_state:
    st.session_state.target_list = [10, 10, 15]              # [추가] 제품별 목표 재고 리스트

# --- 2. 새 제품 등록 섹션 ---
st.header("➕ 새 제품 추가")
with st.form("add_product_form", clear_on_submit=True):
    new_name = st.text_input("추가할 제품 이름을 입력하세요")
    submit_btn = st.form_submit_button("제품 등록")
    
    # [조건문] 입력이 되었고, 중복되지 않은 경우에만 각각의 리스트에 기본값 세팅 후 추가
    if submit_btn and new_name:
        if new_name not in st.session_state.product_list:
            st.session_state.product_list.append(new_name)
            st.session_state.stock_list.append(0)   # 초기 재고 0개
            st.session_state.price_list.append(0)   # 초기 가격 0원
            st.session_state.target_list.append(10) # 초기 목표 재고 기본 10개
            st.success(f"'{new_name}' 제품이 등록되었습니다. 아래에서 상세 값을 설정해주세요!")
        else:
            st.warning("이미 등록된 제품입니다.")

st.divider()

# --- 3. [핵심] 제품별 가격 및 재고 설정 섹션 ---
st.header("⚙️ 제품별 상태 설정 (가격/재고 직접 지정)")
st.write("각 제품의 수치를 바꾸면 상응하는 리스트의 값이 즉시 변경됩니다.")

# [반복문] 제품 리스트의 길이만큼 돌면서 각 제품의 입력창을 생성
for i in range(len(st.session_state.product_list)):
    name = st.session_state.product_list[i]
    
    # 접고 펼칠 수 있는 익스팬더로 제품별 구역 나누기
    with st.expander(f"📦 {name} 관리하기", expanded=True):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # 사용자가 입력한 단가를 가격 리스트의 i번째에 바로 저장
            st.session_state.price_list[i] = st.number_input(
                f"{name} 단가 (원)", 
                min_value=0, step=100, 
                value=st.session_state.price_list[i],
                key=f"price_{i}" # 스트림릿에서 루프를 돌릴 땐 고유한 key가 필요해요!
            )
        with col2:
            # 사용자가 입력한 현재 재고를 재고 리스트의 i번째에 바로 저장
            st.session_state.stock_list[i] = st.number_input(
                f"{name} 현재 재고 (개)", 
                min_value=0, step=1, 
                value=st.session_state.stock_list[i],
                key=f"stock_{i}"
            )
        with col3:
            # 사용자가 입력한 목표 적정 재고를 목표 리스트의 i번째에 바로 저장
            st.session_state.target_list[i] = st.number_input(
                f"{name} 목표 적정 재고 (개)", 
                min_value=0, step=1, 
                value=st.session_state.target_list[i],
                key=f"target_{i}"
            )

st.divider()

# --- 4. 실시간 발주 계산 및 결과 출력 섹션 ---
st.header("📊 실시간 발주 필요 물량 및 정산 리포트")

total_order_cost = 0 # 총 발주 금액 합계 초기화

# [반복문] 인덱스 i를 활용해 상응하는 4개의 리스트 데이터를 가져와 계산
for i in range(len(st.session_state.product_list)):
    name = st.session_state.product_list[i]
    stock = st.session_state.stock_list[i]
    price = st.session_state.price_list[i]
    target = st.session_state.target_list[i] # 이 제품만의 목표 재고
    
    # [조건문] 현재 재고가 각 제품의 목표 재고보다 부족한지 확인
    if stock < target:
        order_qty = target - stock   # 부족한 만큼만 발주 수량 결정
        order_price = order_qty * price # 해당 제품 발주 가격 계산
    else:
        order_qty = 0
        order_price = 0
        
    total_order_cost += order_price # 총합에 누적
    
    # 결과 보여주기
    if order_qty > 0:
        st.write(f"⚠️ **{name}**: **{order_qty}개** 발주 필요 ➡️ 비용: **{order_price:,}원** (목표: {target}개 / 현재: {stock}개)")
    else:
        st.write(f"✅ **{name}**: 재고 충분 (목표: {target}개 / 현재: {stock}개)")

st.divider()
# 최종 합계 금액 표시
st.metric(label="💵 매장 총 발주 필요 금액", value=f"{total_order_cost:,} 원")