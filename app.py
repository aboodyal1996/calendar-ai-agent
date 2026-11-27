import gradio as gr
from langchain_core.messages import HumanMessage, AIMessage
from agent import run_agent


def chat_handler(message: str, history: list) -> str:
    """تحويل سجل Gradio إلى صيغة LangChain وتشغيل الوكيل."""
    langchain_history = []
    for turn in history:
        if isinstance(turn, dict):
            role = turn.get("role")
            content = turn.get("content", "")
            if role == "user":
                langchain_history.append(HumanMessage(content=content))
            elif role == "assistant":
                langchain_history.append(AIMessage(content=content))
        elif isinstance(turn, (list, tuple)) and len(turn) == 2:
            langchain_history.append(HumanMessage(content=turn[0]))
            langchain_history.append(AIMessage(content=turn[1]))

    try:
        return run_agent(message, langchain_history)
    except Exception as e:
        return f"حدث خطأ أثناء تنفيذ الطلب: {str(e)}"


demo = gr.ChatInterface(
    fn=chat_handler,
    title="📅 Calendar AI Assistant (LangChain + Gemini)",
    description=(
        "مساعدك الذكي لإدارة Google Calendar: حجز المواعيد، فحص التوافر، إلغاء الاجتماعات، "
        "وإصدار التقارير اليومية باللغة العربية أو الإنجليزية."
    ),
    examples=[
        "هل لدي أي اجتماعات غداً بين الساعة 10 صباحاً و 2 ظهراً؟",
        "احجز لي اجتماع مراجعة مشروع الذكاء الاصطناعي غداً الساعة 4 عصراً لمدة ساعة",
        "أعطني تقرير مواعيد اليوم بالكامل",
        "ألغِ اجتماع مراجعة مشروع الذكاء الاصطناعي غداً",
    ],
)

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, share=True)