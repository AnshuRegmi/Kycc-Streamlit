import inspect
from streamlit_flow.elements import StreamlitFlowEdge

print("StreamlitFlowEdge signature:")
try:
    print(inspect.signature(StreamlitFlowEdge.__init__))
except Exception as e:
    print(f"Could not get signature: {e}")

