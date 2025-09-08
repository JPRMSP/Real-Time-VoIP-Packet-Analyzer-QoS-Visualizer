import streamlit as st
import numpy as np
import time
import matplotlib.pyplot as plt

st.set_page_config(page_title="Real-Time VoIP QoS Analyzer", layout="wide")

st.title("📞 Real-Time VoIP Packet Analyzer & QoS Visualizer")
st.markdown("Simulate RTP voice packets, impairments, and measure **delay, jitter, packet loss, MOS** in real-time.")

# --- User Controls ---
col1, col2, col3 = st.columns(3)
packet_rate = col1.slider("Packets per second", 10, 100, 50)
loss_rate = col2.slider("Packet Loss (%)", 0, 30, 5)
jitter_ms = col3.slider("Jitter (ms)", 0, 50, 10)

# --- Simulated RTP Packet Stream ---
num_packets = 200
timestamps = np.arange(0, num_packets) / packet_rate  # ideal packet times
arrivals = timestamps + np.random.normal(0, jitter_ms/1000, num_packets)

# Apply packet loss
mask = np.random.rand(num_packets) > (loss_rate/100)
arrivals = arrivals[mask]
timestamps = timestamps[mask]

# --- Metrics Calculation ---
if len(arrivals) > 1:
    delays = arrivals - timestamps
    jitter = np.std(delays) * 1000  # ms
    plr = (num_packets - len(arrivals)) / num_packets * 100
    avg_delay = np.mean(delays) * 1000  # ms

    # MOS (ITU-T E-model simplified)
    R = 94.2 - (0.024 * avg_delay) - (0.11 * max(0, avg_delay - 177.3)) - (2.5 * plr)
    MOS = 1 + (0.035 * R) + (R * (R - 60) * (100 - R) * 7e-6)
    MOS = np.clip(MOS, 1, 4.5)
else:
    jitter, plr, avg_delay, MOS = 0, 0, 0, 0

# --- Display Metrics ---
st.subheader("📊 QoS Metrics")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Avg Delay (ms)", f"{avg_delay:.2f}")
m2.metric("Jitter (ms)", f"{jitter:.2f}")
m3.metric("Packet Loss (%)", f"{plr:.2f}")
m4.metric("MOS", f"{MOS:.2f}")

# --- Visualization ---
st.subheader("📡 Packet Timing Visualization")
fig, ax = plt.subplots()
ax.plot(timestamps, label="Expected Packet Time", marker='o')
ax.plot(arrivals, label="Received Packet Time", marker='x')
ax.set_xlabel("Packet Index")
ax.set_ylabel("Time (s)")
ax.legend()
st.pyplot(fig)

st.markdown("✅ Adjust impairments above and observe how VoIP quality metrics change in real-time!")
