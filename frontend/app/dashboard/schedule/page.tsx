
"use client";

import { useEffect, useMemo, useState } from "react";
import { CalendarDays, Clock, MapPin, RefreshCw } from "lucide-react";
import { getMySchedule, ScheduleMeeting } from "@/lib/api";

const days = [
  { id: 1, name: "دوشنبه" },
  { id: 2, name: "سه‌شنبه" },
  { id: 3, name: "چهارشنبه" },
  { id: 4, name: "پنجشنبه" },
  { id: 5, name: "جمعه" },
  { id: 6, name: "شنبه" },
  { id: 7, name: "یکشنبه" },
];

export default function SchedulePage() {
  const [meetings, setMeetings] = useState<ScheduleMeeting[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadSchedule() {
    try {
      setLoading(true);
      setError("");
      const data = await getMySchedule();
      setMeetings(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "دریافت برنامه هفتگی ناموفق بود.",
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadSchedule();
  }, []);

  const courseCount = useMemo(
    () => new Set(meetings.map((meeting) => meeting.section_id)).size,
    [meetings],
  );

  const dayCount = useMemo(
    () => new Set(meetings.map((meeting) => meeting.day_of_week)).size,
    [meetings],
  );

  return (
    <div className="space-y-6" dir="rtl">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex items-center gap-2 text-sm text-gray-500">
            <CalendarDays size={17} />
            <span>مدیریت آموزشی</span>
          </div>
          <h1 className="mt-2 text-2xl font-bold text-gray-900">
            برنامه هفتگی
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            برنامه کلاس‌های ثبت‌نام‌شده شما در طول هفته
          </p>
        </div>

        <button
          onClick={loadSchedule}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-medium text-gray-700 transition hover:bg-gray-50 disabled:opacity-50"
        >
          <RefreshCw size={16} className={loading ? "animate-spin" : ""} />
          بروزرسانی
        </button>
      </div>

      {!loading && !error && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <p className="text-sm text-gray-500">تعداد دروس</p>
            <p className="mt-2 text-2xl font-bold text-gray-900">
              {courseCount}
            </p>
          </div>
          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <p className="text-sm text-gray-500">روزهای دارای کلاس</p>
            <p className="mt-2 text-2xl font-bold text-gray-900">
              {dayCount}
            </p>
          </div>
        </div>
      )}

      {loading ? (
        <div className="rounded-2xl border border-gray-100 bg-white p-12 text-center text-gray-500">
          در حال دریافت برنامه هفتگی...
        </div>
      ) : error ? (
        <div className="rounded-2xl border border-red-100 bg-red-50 p-6 text-center">
          <p className="text-sm text-red-600">{error}</p>
          <button
            onClick={loadSchedule}
            className="mt-4 rounded-lg bg-red-600 px-4 py-2 text-sm text-white hover:bg-red-700"
          >
            تلاش مجدد
          </button>
        </div>
      ) : meetings.length === 0 ? (
        <div className="rounded-2xl border border-gray-100 bg-white p-12 text-center">
          <CalendarDays className="mx-auto text-gray-300" size={40} />
          <p className="mt-4 font-medium text-gray-800">
            برنامه‌ای برای نمایش وجود ندارد.
          </p>
          <p className="mt-2 text-sm text-gray-500">
            پس از ثبت‌نام در دروس دارای زمان‌بندی، کلاس‌ها اینجا نمایش داده می‌شوند.
          </p>
        </div>
      ) : (
        <div className="space-y-5">
          {days.map((day) => {
            const dayMeetings = meetings
              .filter((meeting) => meeting.day_of_week === day.id)
              .sort((a, b) => a.starts_at.localeCompare(b.starts_at));

            return (
              <section
                key={day.id}
                className="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm"
              >
                <div className="border-b border-gray-100 bg-gray-50 px-5 py-4">
                  <h2 className="font-semibold text-gray-800">{day.name}</h2>
                  <p className="mt-1 text-xs text-gray-500">
                    {dayMeetings.length} کلاس
                  </p>
                </div>

                {dayMeetings.length > 0 ? (
                  <div className="divide-y divide-gray-100">
                    {dayMeetings.map((meeting) => (
                      <div
                        key={meeting.meeting_id}
                        className="flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between"
                      >
                        <div>
                          <p className="font-semibold text-gray-900">
                            {meeting.course_title}
                          </p>
                          <p className="mt-1 text-sm text-gray-500">
                            {meeting.course_code} · گروه {meeting.section_code}
                          </p>
                          <p className="mt-2 text-xs text-gray-400">
                            {meeting.term_code}
                          </p>
                        </div>

                        <div className="flex flex-wrap gap-4 text-sm text-gray-600">
                          <div className="flex items-center gap-2">
                            <Clock size={16} className="text-blue-600" />
                            <span dir="ltr">
                              {meeting.starts_at.slice(0, 5)} -{" "}
                              {meeting.ends_at.slice(0, 5)}
                            </span>
                          </div>
                          <div className="flex items-center gap-2">
                            <MapPin size={16} className="text-blue-600" />
                            <span>{meeting.room || "تعیین نشده"}</span>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="p-5 text-sm text-gray-400">
                    کلاسی برای این روز ثبت نشده است.
                  </p>
                )}
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
}
