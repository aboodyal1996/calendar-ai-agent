import os
import datetime
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from calendar_tools import calendar_tools

# تحميل مفتاح GOOGLE_API_KEY من ملف .env
load_dotenv()


def get_current_riyadh_time() -> str:
    """إرجاع التاريخ والوقت الحالي بتوقيت الرياض لمساعدة النموذج على فهم التواريخ النسبية."""
    now = datetime.datetime.now(ZoneInfo("Asia/Riyadh"))
    days_ar = {
        "Monday": "الإثنين",
        "Tuesday": "الثلاثاء",
        "Wednesday": "الأربعاء",
        "Thursday": "الخميس",
        "Friday": "الجمعة",
        "Saturday": "السبت",
        "Sunday": "الأحد",
    }
    day_name = days_ar.get(now.strftime("%A"), now.strftime("%A"))
    return f"{now.strftime('%Y-%m-%d %H:%M:%S')} ({day_name}) بتوقيت الرياض (+03:00)"


def create_calendar_agent() -> AgentExecutor:
    """بناء وربط وكيل LangChain مع Gemini API وأدوات Google Calendar."""
    llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)

    system_prompt = f"""أنت مساعد شخصي ذكي ومتقدم لإدارة المواعيد عبر Google Calendar.
الوقت والتاريخ الحالي هو: {get_current_riyadh_time()}.

لديك 4 أدوات أساسية:
1. `book_event`: لحجز موعد جديد (إذا لم يحدد المستخدم مدة الاجتماع، اجعلها ساعة واحدة افتراضياً).
2. `check_availability`: لفحص التفرغ في وقت أو يوم محدد.
3. `cancel_event`: لإلغاء موعد (استخدم الاسم والتاريخ أو الـ Event ID).
4. `generate_daily_report`: لإنشاء تقرير منظم بمواعيد يوم كامل.

قواعد العمل:
- استخدم دائماً المنطقة الزمنية +03:00 (توقيت الرياض) عند تمرير الأوقات بصيغة ISO 8601 (مثال: 2026-11-28T10:00:00+03:00).
- قبل حجز أي موعد جديد، يُفضل فحص التوفر أولاً باستخدام `check_availability` لتنبيه المستخدم في حال وجود تعارض، أو احجز مباشرة إذا طلب ذلك بوضوح.
- أجب بنفس لغة المستخدم (العربية أو الإنجليزية) بأسلوب واضح ومنظم."""

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    agent = create_tool_calling_agent(llm, calendar_tools, prompt)

    agent_executor = AgentExecutor(
        agent=agent,
        tools=calendar_tools,
        verbose=True,  # يعرض خطوات تفكير الـ Agent واستدعاء الأدوات في التيرمينال
        handle_parsing_errors=True,
    )
    return agent_executor


def run_agent(user_input: str, history: list) -> str:
    """تشغيل الوكيل مع تمرير سجل المحادثة السابق."""
    agent_executor = create_calendar_agent()

    # تحويل سجل محادثة Gradio إلى رسائل LangChain
    chat_history = []
    for msg in history:
        if msg["role"] == "user":
            chat_history.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            chat_history.append(AIMessage(content=msg["content"]))

    response = agent_executor.invoke(
        {"input": user_input, "chat_history": chat_history}
    )
    return response["output"]