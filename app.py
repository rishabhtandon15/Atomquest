import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time

# Page configuration
st.set_page_config(
    page_title="CleanBot Pro - Control Center",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main {
        padding: 0rem 1rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding: 0px 24px;
        background-color: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: rgba(0, 150, 255, 0.3);
    }
    h1 {
        background: linear-gradient(90deg, #00d4ff, #0099ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 800;
    }
    .metric-card {
        background: linear-gradient(135deg, rgba(0, 150, 255, 0.1), rgba(0, 212, 255, 0.05));
        padding: 20px;
        border-radius: 15px;
        border: 1px solid rgba(0, 150, 255, 0.3);
        backdrop-filter: blur(10px);
    }
    .stButton>button {
        background: linear-gradient(90deg, #0099ff, #00d4ff);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 10px 30px;
        font-weight: 600;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0, 150, 255, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'bot_position' not in st.session_state:
    st.session_state.bot_position = [0, 0]
if 'cleaning_path' not in st.session_state:
    st.session_state.cleaning_path = []
if 'battery_level' not in st.session_state:
    st.session_state.battery_level = 100
if 'cleaning_mode' not in st.session_state:
    st.session_state.cleaning_mode = 'Auto'
if 'total_cleaned' not in st.session_state:
    st.session_state.total_cleaned = 0
if 'is_cleaning' not in st.session_state:
    st.session_state.is_cleaning = False

# Header
st.title("🤖 CleanBot Pro - Control Center")
st.markdown("### Advanced AI-Powered Cleaning Robot Management System")

# Sidebar
with st.sidebar:
    st.image("newgen_logo.jpg", use_container_width=True)
    st.markdown("## 🎛️ Control Panel")
    
    st.markdown("### Bot Status")
    status = "🟢 Active" if st.session_state.is_cleaning else "🟡 Standby"
    st.markdown(f"**Status:** {status}")
    st.markdown(f"**Battery:** {st.session_state.battery_level}%")
    st.progress(st.session_state.battery_level / 100)
    
    st.markdown("---")
    st.markdown("### Quick Actions")
    
    if st.button("🏠 Return to Dock", use_container_width=True):
        st.session_state.is_cleaning = False
        st.success("Bot returning to dock...")
    
    if st.button("⚡ Boost Clean", use_container_width=True):
        st.session_state.cleaning_mode = "Turbo"
        st.success("Turbo mode activated!")
    
    if st.button("🔄 Reset Stats", use_container_width=True):
        st.session_state.total_cleaned = 0
        st.session_state.cleaning_path = []
        st.success("Statistics reset!")

# Tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📍 Live Simulation", 
    "📊 Analytics", 
    "🗺️ Map Builder", 
    "⚙️ Settings",
    "📅 Schedule",
    "🔧 Diagnostics"
])

# TAB 1: LIVE SIMULATION
with tab1:
    st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 30px; border-radius: 20px; margin-bottom: 20px;'>
        <h2 style='color: white; margin: 0;'>🎮 Real-Time Movement Simulation</h2>
        <p style='color: rgba(255,255,255,0.9); margin: 5px 0 0 0;'>
            Watch your CleanBot navigate and clean in real-time
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Simulation controls
        st.markdown("### 🎯 Simulation Controls")
        
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            room_size = st.slider("Room Size (m)", 5, 20, 10)
        with col_b:
            speed = st.slider("Bot Speed", 1, 10, 5)
        with col_c:
            obstacles = st.slider("Obstacles", 0, 10, 3)
        
        # Generate trajectory
        if st.button("▶️ Start Simulation", use_container_width=True):
            st.session_state.is_cleaning = True
            
        if st.button("⏸️ Pause Simulation", use_container_width=True):
            st.session_state.is_cleaning = False
        
        # Create simulation
        fig = go.Figure()
        
        # Room boundaries
        fig.add_trace(go.Scatter(
            x=[0, room_size, room_size, 0, 0],
            y=[0, 0, room_size, room_size, 0],
            mode='lines',
            line=dict(color='cyan', width=3),
            name='Room Boundary',
            fill='toself',
            fillcolor='rgba(0, 150, 255, 0.05)'
        ))
        
        # Generate random obstacles
        np.random.seed(42)
        obs_x = np.random.uniform(1, room_size-1, obstacles)
        obs_y = np.random.uniform(1, room_size-1, obstacles)
        
        fig.add_trace(go.Scatter(
            x=obs_x,
            y=obs_y,
            mode='markers',
            marker=dict(size=20, color='red', symbol='square'),
            name='Obstacles'
        ))
        
        # Generate cleaning path (zigzag pattern)
        if st.session_state.is_cleaning:
            path_x, path_y = [], []
            step = 0.5
            for i in np.arange(0, room_size, step):
                if int(i/step) % 2 == 0:
                    path_x.extend(np.linspace(0, room_size, 20))
                    path_y.extend([i] * 20)
                else:
                    path_x.extend(np.linspace(room_size, 0, 20))
                    path_y.extend([i] * 20)
            
            # Animate along path
            current_idx = int(time.time() * speed) % len(path_x)
            
            # Cleaned path
            fig.add_trace(go.Scatter(
                x=path_x[:current_idx],
                y=path_y[:current_idx],
                mode='lines',
                line=dict(color='lightgreen', width=2),
                name='Cleaned Path'
            ))
            
            # Current bot position
            fig.add_trace(go.Scatter(
                x=[path_x[current_idx]],
                y=[path_y[current_idx]],
                mode='markers',
                marker=dict(size=25, color='gold', symbol='circle',
                          line=dict(color='orange', width=3)),
                name='CleanBot'
            ))
            
            # Update stats
            st.session_state.total_cleaned = (current_idx / len(path_x)) * room_size * room_size
            if current_idx % 10 == 0 and st.session_state.battery_level > 0:
                st.session_state.battery_level = max(0, st.session_state.battery_level - 0.1)
        
        fig.update_layout(
            title="Real-Time Cleaning Simulation",
            xaxis_title="X Position (meters)",
            yaxis_title="Y Position (meters)",
            showlegend=True,
            height=500,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0.02)',
            font=dict(color='white'),
            xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.1)')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 📈 Live Stats")
        
        st.metric("Area Cleaned", f"{st.session_state.total_cleaned:.1f} m²", 
                 delta=f"+{speed*0.5:.1f} m²/min" if st.session_state.is_cleaning else "0")
        
        st.metric("Battery Level", f"{st.session_state.battery_level:.0f}%",
                 delta=f"-{0.1 if st.session_state.is_cleaning else 0}%/s")
        
        st.metric("Current Mode", st.session_state.cleaning_mode)
        
        st.markdown("---")
        
        st.markdown("### 🎨 Cleaning Mode")
        mode = st.selectbox("Select Mode", ["Auto", "Spot", "Edge", "Turbo", "Quiet"])
        st.session_state.cleaning_mode = mode
        
        st.markdown("### 🔊 Audio Alerts")
        st.checkbox("Enable voice notifications", value=True)
        st.checkbox("Play completion sound", value=True)

# TAB 2: ANALYTICS
with tab2:
    st.markdown("""
    <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                padding: 30px; border-radius: 20px; margin-bottom: 20px;'>
        <h2 style='color: white; margin: 0;'>📊 Performance Analytics</h2>
        <p style='color: rgba(255,255,255,0.9); margin: 5px 0 0 0;'>
            Comprehensive insights into your CleanBot's performance
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Generate sample data
    dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
    cleaning_data = pd.DataFrame({
        'Date': dates,
        'Area Cleaned (m²)': np.random.uniform(40, 120, 30),
        'Battery Used (%)': np.random.uniform(20, 80, 30),
        'Duration (min)': np.random.uniform(30, 90, 30),
        'Efficiency Score': np.random.uniform(75, 98, 30)
    })
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class='metric-card'>
            <h3>🏆 Total Cleaned</h3>
            <h2 style='color: #00d4ff;'>2,456 m²</h2>
            <p>+12% from last month</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class='metric-card'>
            <h3>⚡ Avg Efficiency</h3>
            <h2 style='color: #00ff88;'>94.2%</h2>
            <p>+3.5% improvement</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class='metric-card'>
            <h3>🔋 Battery Health</h3>
            <h2 style='color: #ffaa00;'>96%</h2>
            <p>Excellent condition</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class='metric-card'>
            <h3>🕐 Runtime</h3>
            <h2 style='color: #ff6b9d;'>47.5 hrs</h2>
            <p>This month</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Area cleaned over time
        fig1 = px.area(cleaning_data, x='Date', y='Area Cleaned (m²)',
                      title='Daily Cleaning Coverage',
                      color_discrete_sequence=['#00d4ff'])
        fig1.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0.02)',
            font=dict(color='white')
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Efficiency score trend
        fig2 = px.line(cleaning_data, x='Date', y='Efficiency Score',
                      title='Efficiency Trend',
                      markers=True,
                      color_discrete_sequence=['#00ff88'])
        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0.02)',
            font=dict(color='white')
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Battery usage heatmap
    st.markdown("### 🔋 Battery Usage Patterns")
    hours = np.arange(24)
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    battery_heatmap = np.random.uniform(10, 40, (7, 24))
    
    fig3 = go.Figure(data=go.Heatmap(
        z=battery_heatmap,
        x=hours,
        y=days,
        colorscale='Viridis',
        colorbar=dict(title='Battery %')
    ))
    fig3.update_layout(
        title='Weekly Battery Usage Pattern',
        xaxis_title='Hour of Day',
        yaxis_title='Day of Week',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig3, use_container_width=True)

# TAB 3: MAP BUILDER
with tab3:
    st.markdown("""
    <div style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
                padding: 30px; border-radius: 20px; margin-bottom: 20px;'>
        <h2 style='color: white; margin: 0;'>🗺️ Custom Map Builder</h2>
        <p style='color: rgba(255,255,255,0.9); margin: 5px 0 0 0;'>
            Design your room layout and define cleaning zones
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Interactive map builder
        st.markdown("### 🎨 Design Your Floor Plan")
        
        map_size = st.slider("Map Size", 10, 30, 15, key="map_size")
        
        # Create grid
        grid = np.zeros((map_size, map_size))
        
        # Sample rooms
        grid[2:8, 2:8] = 1  # Living room
        grid[2:8, 10:15] = 2  # Kitchen
        grid[10:15, 2:8] = 3  # Bedroom
        grid[10:15, 10:15] = 4  # Bathroom
        
        fig = go.Figure(data=go.Heatmap(
            z=grid,
            colorscale=[[0, '#1a1a2e'], [0.25, '#16213e'], [0.5, '#0f3460'], 
                       [0.75, '#533483'], [1, '#e94560']],
            showscale=False
        ))
        
        fig.update_layout(
            title='Interactive Floor Plan',
            height=500,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
            xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)'),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 🏷️ Zone Management")
        
        st.markdown("#### Add Zone")
        zone_name = st.text_input("Zone Name", "Living Room")
        zone_type = st.selectbox("Zone Type", ["High Traffic", "Medium", "Low Traffic", "No-Go Zone"])
        priority = st.slider("Cleaning Priority", 1, 5, 3)
        
        if st.button("➕ Add Zone", use_container_width=True):
            st.success(f"Zone '{zone_name}' added!")
        
        st.markdown("---")
        st.markdown("#### Saved Zones")
        zones = ["Living Room (High)", "Kitchen (High)", "Bedroom (Medium)", "Bathroom (Low)"]
        for zone in zones:
            col_a, col_b = st.columns([3, 1])
            with col_a:
                st.text(zone)
            with col_b:
                st.button("🗑️", key=f"del_{zone}")

# TAB 4: SETTINGS
with tab4:
    st.markdown("""
    <div style='background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); 
                padding: 30px; border-radius: 20px; margin-bottom: 20px;'>
        <h2 style='color: white; margin: 0;'>⚙️ Advanced Settings</h2>
        <p style='color: rgba(255,255,255,0.9); margin: 5px 0 0 0;'>
            Customize your CleanBot's behavior and preferences
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🤖 Bot Configuration")
        
        st.slider("Suction Power (%)", 0, 100, 80)
        st.slider("Water Flow Rate", 0, 100, 60)
        st.slider("Brush Speed (RPM)", 100, 300, 200)
        
        st.markdown("### 🧭 Navigation Settings")
        st.selectbox("Navigation Mode", ["Smart Mapping", "Random", "Edge First", "Spiral"])
        st.checkbox("Avoid Carpets in Mop Mode", value=True)
        st.checkbox("Return to Dock When Low Battery", value=True)
        
    with col2:
        st.markdown("### 🔔 Notifications")
        
        st.checkbox("Cleaning Complete", value=True)
        st.checkbox("Error Alerts", value=True)
        st.checkbox("Maintenance Reminders", value=True)
        st.checkbox("Weekly Reports", value=True)
        
        st.markdown("### 🌐 Connectivity")
        st.text_input("WiFi Network", "Home_Network_5G")
        st.selectbox("Cloud Sync", ["Enabled", "Disabled"])
        st.button("🔄 Sync Now", use_container_width=True)

# TAB 5: SCHEDULE
with tab5:
    st.markdown("""
    <div style='background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); 
                padding: 30px; border-radius: 20px; margin-bottom: 20px;'>
        <h2 style='color: #333; margin: 0;'>📅 Cleaning Schedule</h2>
        <p style='color: rgba(0,0,0,0.7); margin: 5px 0 0 0;'>
            Set up automated cleaning routines
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 🕐 Create New Schedule")
        
        schedule_name = st.text_input("Schedule Name", "Weekday Morning Clean")
        days = st.multiselect("Days", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
                             default=["Monday", "Wednesday", "Friday"])
        time_slot = st.time_input("Start Time", datetime.strptime("09:00", "%H:%M").time())
        zones_to_clean = st.multiselect("Zones", ["Living Room", "Kitchen", "Bedroom", "Bathroom"],
                                       default=["Living Room", "Kitchen"])
        
        if st.button("💾 Save Schedule", use_container_width=True):
            st.success("Schedule saved successfully!")
    
    with col2:
        st.markdown("### 📋 Active Schedules")
        
        schedules = [
            {"name": "Weekday Morning", "time": "09:00", "days": "Mon, Wed, Fri", "status": "✅"},
            {"name": "Weekend Deep Clean", "time": "10:00", "days": "Sat, Sun", "status": "✅"},
            {"name": "Evening Quick Clean", "time": "18:00", "days": "Daily", "status": "⏸️"}
        ]
        
        for idx, schedule in enumerate(schedules):
            with st.expander(f"{schedule['status']} {schedule['name']} - {schedule['time']}"):
                st.write(f"**Days:** {schedule['days']}")
                col_a, col_b = st.columns(2)
                with col_a:
                    st.button("✏️ Edit", key=f"edit_{idx}")
                with col_b:
                    st.button("🗑️ Delete", key=f"delete_{idx}")

# TAB 6: DIAGNOSTICS
with tab6:
    st.markdown("""
    <div style='background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%); 
                padding: 30px; border-radius: 20px; margin-bottom: 20px;'>
        <h2 style='color: white; margin: 0;'>🔧 System Diagnostics</h2>
        <p style='color: rgba(255,255,255,0.9); margin: 5px 0 0 0;'>
            Monitor hardware health and performance metrics
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🔋 Battery Health")
        battery_health = 96
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=battery_health,
            title={'text': "Battery Health"},
            gauge={'axis': {'range': [None, 100]},
                  'bar': {'color': "#00d4ff"},
                  'steps': [
                      {'range': [0, 50], 'color': "rgba(255,0,0,0.3)"},
                      {'range': [50, 80], 'color': "rgba(255,255,0,0.3)"},
                      {'range': [80, 100], 'color': "rgba(0,255,0,0.3)"}],
                  'threshold': {'line': {'color': "red", 'width': 4},
                              'thickness': 0.75, 'value': 90}}
        ))
        fig.update_layout(height=250, paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 🌀 Brush Condition")
        brush_health = 87
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=brush_health,
            title={'text': "Brush Wear"},
            gauge={'axis': {'range': [None, 100]},
                  'bar': {'color': "#00ff88"},
                  'steps': [
                      {'range': [0, 50], 'color': "rgba(255,0,0,0.3)"},
                      {'range': [50, 80], 'color': "rgba(255,255,0,0.3)"},
                      {'range': [80, 100], 'color': "rgba(0,255,0,0.3)"}]}
        ))
        fig.update_layout(height=250, paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
        st.plotly_chart(fig, use_container_width=True)
    
    with col3:
        st.markdown("### 💨 Filter Status")
        filter_health = 72
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=filter_health,
            title={'text': "Filter Life"},
            gauge={'axis': {'range': [None, 100]},
                  'bar': {'color': "#ffaa00"},
                  'steps': [
                      {'range': [0, 50], 'color': "rgba(255,0,0,0.3)"},
                      {'range': [50, 80], 'color': "rgba(255,255,0,0.3)"},
                      {'range': [80, 100], 'color': "rgba(0,255,0,0.3)"}]}
        ))
        fig.update_layout(height=250, paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🛠️ Maintenance Log")
        maintenance = pd.DataFrame({
            'Date': ['2025-10-10', '2025-10-05', '2025-09-28'],
            'Action': ['Filter Replaced', 'Brush Cleaned', 'Sensor Calibration'],
            'Status': ['✅ Complete', '✅ Complete', '✅ Complete']
        })
        st.dataframe(maintenance, use_container_width=True, hide_index=True)
        
        if st.button("📝 Log New Maintenance", use_container_width=True):
            st.info("Maintenance logged!")
    
    with col2:
        st.markdown("### ⚠️ System Alerts")
        alerts = [
            {"level": "ℹ️", "message": "Next filter change due in 15 days", "color": "blue"},
            {"level": "⚠️", "message": "Dustbin 85% full - Empty soon", "color": "orange"},
            {"level": "✅", "message": "All sensors functioning normally", "color": "green"}
        ]
        
        for alert in alerts:
            st.markdown(f"""
            <div style='background: rgba(0,0,0,0.2); padding: 15px; 
                        border-radius: 10px; margin-bottom: 10px;
                        border-left: 4px solid {alert['color']};'>
                {alert['level']} {alert['message']}
            </div>
            """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: rgba(255,255,255,0.5); padding: 20px;'>
    <p>🤖 CleanBot Pro v3.0 | © 2025 Advanced Robotics | System Status: 🟢 Online</p>
</div>
""", unsafe_allow_html=True)