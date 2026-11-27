import os
import datetime
from typing import Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from langchain_core.tools import tool

# صلاحيات كاملة للقراءة والكتابة والحذف
SCOPES = ["https://www.googleapis.com/auth/calendar"]
TIMEZONE = "Asia/Riyadh"


def get_calendar_service():
    """تهيئة الاتصال بـ Google Calendar API حسب الدليل الرسمي."""
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists("credentials.json"):
                raise FileNotFoundError(
                    "ملف credentials.json غير موجود في مجلد المشروع."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


@tool
def book_event(
    summary: str,
    start_time: str,
    end_time: str,
    description: Optional[str] = "",
) -> str:
    """
    حجز موعد جديد في Google Calendar.
    Args:
        summary: عنوان الموعد أو الاجتماع.
        start_time: وقت البداية بصيغة ISO (مثال: '2026-11-27T10:00:00+03:00').
        end_time: وقت النهاية بصيغة ISO (مثال: '2026-11-27T11:00:00+03:00').
        description: وصف أو تفاصيل إضافية للموعد (اختياري).
    """
    try:
        service = get_calendar_service()
        event_body = {
            "summary": summary,
            "description": description,
            "start": {"dateTime": start_time, "timeZone": TIMEZONE},
            "end": {"dateTime": end_time, "timeZone": TIMEZONE},
        }
        event = (
            service.events()
            .insert(calendarId="primary", body=event_body)
            .execute()
        )
        return (
            f"تم حجز الموعد بنجاح!\n"
            f"- العنوان: {event.get('summary')}\n"
            f"- البداية: {start_time}\n"
            f"- المعرّف (Event ID): {event.get('id')}\n"
            f"- الرابط: {event.get('htmlLink')}"
        )
    except HttpError as error:
        return f"حدث خطأ أثناء حجز الموعد: {error}"


@tool
def check_availability(start_time: str, end_time: str) -> str:
    """
    التحقق مما إذا كان لدى المستخدم اجتماعات أو مواعيد في فترة زمنية محددة.
    Args:
        start_time: بداية الفترة بصيغة ISO (مثال: '2026-11-27T09:00:00+03:00').
        end_time: نهاية الفترة بصيغة ISO (مثال: '2026-11-27T17:00:00+03:00').
    """
    try:
        service = get_calendar_service()
        events_result = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=start_time,
                timeMax=end_time,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        events = events_result.get("items", [])

        if not events:
            return "الوقت متاح بالكامل، لا توجد أي اجتماعات في هذه الفترة."

        result_lines = ["يوجد المواعيد التالية في هذه الفترة:"]
        for event in events:
            start = event["start"].get("dateTime", event["start"].get("date"))
            end = event["end"].get("dateTime", event["end"].get("date"))
            result_lines.append(
                f"- {event.get('summary', 'بدون عنوان')} | من {start} إلى {end} (ID: {event['id']})"
            )
        return "\n".join(result_lines)
    except HttpError as error:
        return f"حدث خطأ أثناء فحص المواعيد: {error}"


@tool
def cancel_event(
    event_id: Optional[str] = None,
    event_summary: Optional[str] = None,
    date_str: Optional[str] = None,
) -> str:
    """
    إلغاء وحذف موعد من Google Calendar إما باستخدام معرّف الحدث (event_id) مباشرة
    أو بالبحث عن اسم الموعد (event_summary) في تاريخ معين (YYYY-MM-DD).
    """
    try:
        service = get_calendar_service()

        # الحالة 1: الحذف المباشر عبر Event ID
        if event_id:
            service.events().delete(
                calendarId="primary", eventId=event_id
            ).execute()
            return f"تم إلغاء الموعد بنجاح (ID: {event_id})."

        # الحالة 2: البحث بالاسم والتاريخ ثم الحذف
        if event_summary:
            time_min = None
            time_max = None
            if date_str:
                time_min = f"{date_str}T00:00:00+03:00"
                time_max = f"{date_str}T23:59:59+03:00"

            events_result = (
                service.events()
                .list(
                    calendarId="primary",
                    q=event_summary,
                    timeMin=time_min,
                    timeMax=time_max,
                    singleEvents=True,
                )
                .execute()
            )
            events = events_result.get("items", [])

            if not events:
                return f"لم يتم العثور على موعد يطابق '{event_summary}'."

            target_event = events[0]
            service.events().delete(
                calendarId="primary", eventId=target_event["id"]
            ).execute()
            return (
                f"تم إلغاء الموعد '{target_event.get('summary')}' بنجاح."
            )

        return "يرجى تزويدي بمعرّف الموعد (event_id) أو اسم الموعد لإلغائه."
    except HttpError as error:
        return f"حدث خطأ أثناء إلغاء الموعد: {error}"


@tool
def generate_daily_report(date_str: str) -> str:
    """
    إنشاء تقرير شامل بجميع مواعيد وأحداث يوم محدد للمستخدم.
    Args:
        date_str: التاريخ بصيغة YYYY-MM-DD (مثال: '2026-11-27').
    """
    try:
        service = get_calendar_service()
        time_min = f"{date_str}T00:00:00+03:00"
        time_max = f"{date_str}T23:59:59+03:00"

        events_result = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        events = events_result.get("items", [])

        if not events:
            return f"تقرير يوم {date_str}: جدولك فارغ تماماً، لا توجد مواعيد مسجلة."

        report = [f"📅 تقرير المواعيد ليوم {date_str} (إجمالي المواعيد: {len(events)}):"]
        for idx, event in enumerate(events, 1):
            start = event["start"].get("dateTime", event["start"].get("date"))
            end = event["end"].get("dateTime", event["end"].get("date"))
            summary = event.get("summary", "بدون عنوان")
            desc = event.get("description", "لا يوجد وصف")
            report.append(
                f"{idx}. **{summary}**\n   - الوقت: {start} ➔ {end}\n   - التفاصيل: {desc}\n   - ID: {event['id']}"
            )
        return "\n".join(report)
    except HttpError as error:
        return f"حدث خطأ أثناء إنشاء التقرير اليومي: {error}"


# تصدير قائمة الأدوات لاستخدامها في الـ Agent
calendar_tools = [
    book_event,
    check_availability,
    cancel_event,
    generate_daily_report,
]