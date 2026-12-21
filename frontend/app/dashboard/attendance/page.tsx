
"use client";

import { useEffect, useMemo, useState } from "react";
import {
  CalendarCheck,
  CalendarDays,
  CheckCircle2,
  Clock,
  FileText,
  RefreshCw,
  XCircle,
} from "lucide-react";
import {
  AttendanceRecord,
  getMyAttendance,
} from "@/lib/api";

const statusConfig = {
  present: {
    label: "حاضر",
    color: "bg-green-50 text-green-700 border-green-200",
  },
  absent: {
    label: "غایب",
    color: "bg-red-50 text-red-700 border-red-200",
  },
  late: {
    label: "با تأخیر",
    color: "bg-amber-50 text-amber-700 border-amber-200",
  },
  excused: {
    label: "غیبت موجه",
    color: "bg-blue-50 text-blue-700 border-blue-200",
  },
};

export default function AttendancePage() {
  const [records, setRecords] = useState<AttendanceRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedCourse, setSelectedCourse] = useState("all");

  async function loadAttendance() {
    try {
      setLoading(true);
      setError("");
      const data = await getMyAttendance();
      setRecords(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "دریافت سوابق حضور و غیاب ناموفق بود.",
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadAttendance();
  }, []);

  const courses = useMemo(() => {
    const uniqueCourses = new Map<string, string>();

    records.forEach((record) => {
      uniqueCourses.set(record.course_code, record.course_title);
    });

    return Array.from(uniqueCourses.entries()).map(([code, title]) => ({
      code,
      title,
    }));
  }, [records]);

  const stats = useMemo(
    () => ({
      total: records.length,
      present: records.filter((r) => r.status === "present").length,
      absent: records.filter((r) => r.status === "absent").length,
      late: records.filter((r) => r.status === "late").length,
      excused: records.filter((r) => r.status === "excused").length,
    }),
    [records],
  );

  const attendanceRate = useMemo(() => {
    if (stats.total === 0) return 0;

    return Math.round(
      ((stats.present + stats.late) / stats.total) * 100,
    );
  }, [stats]);

  const filteredRecords = useMemo(() => {
    return records.filter(
      (record) =>
        selectedCourse === "all" ||
        record.course_code === selectedCourse,
    );
  }, [records, selectedCourse]);

  return (
    <div className="space-y-6" dir="rtl">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex items-center gap-2 text-sm text-gray-500">
            <CalendarCheck size={17} />
            <span>مدیریت آموزشی</span>
          </div>
          <h1 className="mt-2 text-2xl font-bold text-gray-900">
            حضور و غیاب
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            مشاهده سوابق حضور و غیاب جلسات تمام دروس
          </p>
        </div>

        <button
          onClick={loadAttendance}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-medium text-gray-700 transition hover:bg-gray-50 disabled:opacity-50"
        >
          <RefreshCw
            size={16}
            className={loading ? "animate-spin" : ""}
          />
          بروزرسانی
        </button>
      </div>

      {loading ? (
        <div className="rounded-2xl border border-gray-100 bg-white p-12 text-center text-gray-500">
          در حال دریافت سوابق حضور و غیاب...
        </div>
      ) : error ? (
        <div className="rounded-2xl border border-red-100 bg-red-50 p-6 text-center">
          <p className="text-sm text-red-600">{error}</p>
          <button
            onClick={loadAttendance}
            className="mt-4 rounded-lg bg-red-600 px-4 py-2 text-sm text-white hover:bg-red-700"
          >
            تلاش مجدد
          </button>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
            <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-sm text-gray-500">کل جلسات</p>
                <CalendarDays size={19} className="text-gray-400" />
              </div>
              <p className="mt-3 text-2xl font-bold text-gray-900">
                {stats.total}
              </p>
            </div>

            <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-sm text-gray-500">حضور</p>
                <CheckCircle2 size={19} className="text-green-600" />
              </div>
              <p className="mt-3 text-2xl font-bold text-green-700">
                {stats.present}
              </p>
            </div>

            <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-sm text-gray-500">غیبت</p>
                <XCircle size={19} className="text-red-600" />
              </div>
              <p className="mt-3 text-2xl font-bold text-red-700">
                {stats.absent}
              </p>
            </div>

            <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-sm text-gray-500">تأخیر</p>
                <Clock size={19} className="text-amber-600" />
              </div>
              <p className="mt-3 text-2xl font-bold text-amber-700">
                {stats.late}
              </p>
            </div>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <div className="flex items-center justify-between gap-4">
              <div>
                <p className="font-semibold text-gray-800">
                  نرخ حضور
                </p>
                <p className="mt-1 text-sm text-gray-500">
                  حضور و تأخیر نسبت به کل جلسات ثبت‌شده
                </p>
              </div>
              <p className="text-2xl font-bold text-blue-700">
                {attendanceRate}%
              </p>
            </div>

            <div className="mt-4 h-3 overflow-hidden rounded-full bg-gray-100">
              <div
                className="h-full rounded-full bg-blue-600 transition-all"
                style={{ width: `${attendanceRate}%` }}
              />
            </div>

            <p className="mt-3 text-xs text-gray-400">
              {stats.excused} غیبت موجه
            </p>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white shadow-sm">
            <div className="flex flex-col gap-4 border-b border-gray-100 p-5 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="font-semibold text-gray-900">
                  جزئیات جلسات
                </h2>
                <p className="mt-1 text-sm text-gray-500">
                  تاریخ و وضعیت حضور شما در هر کلاس
                </p>
              </div>

              <select
                value={selectedCourse}
                onChange={(event) => setSelectedCourse(event.target.value)}
                className="rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm outline-none focus:border-blue-500"
              >
                <option value="all">تمام دروس</option>
                {courses.map((course) => (
                  <option key={course.code} value={course.code}>
                    {course.code} - {course.title}
                  </option>
                ))}
              </select>
            </div>

            {filteredRecords.length > 0 ? (
              <div className="overflow-x-auto">
                <table className="w-full text-right text-sm">
                  <thead className="bg-gray-50 text-gray-500">
                    <tr>
                      <th className="whitespace-nowrap px-5 py-4 font-medium">
                        درس
                      </th>
                      <th className="whitespace-nowrap px-5 py-4 font-medium">
                        تاریخ جلسه
                      </th>
                      <th className="whitespace-nowrap px-5 py-4 font-medium">
                        موضوع جلسه
                      </th>
                      <th className="whitespace-nowrap px-5 py-4 font-medium">
                        وضعیت
                      </th>
                      <th className="whitespace-nowrap px-5 py-4 font-medium">
                        توضیحات
                      </th>
                    </tr>
                  </thead>

                  <tbody className="divide-y divide-gray-100">
                    {filteredRecords.map((record) => {
                      const status = statusConfig[record.status];

                      return (
                        <tr
                          key={record.id}
                          className="transition hover:bg-gray-50"
                        >
                          <td className="whitespace-nowrap px-5 py-4">
                            <p className="font-semibold text-gray-800">
                              {record.course_title}
                            </p>
                            <p className="mt-1 text-xs text-gray-400">
                              {record.course_code}
                            </p>
                          </td>

                          <td className="whitespace-nowrap px-5 py-4 text-gray-600">
                            {record.session_date}
                          </td>

                          <td className="px-5 py-4 text-gray-600">
                            {record.topic || "—"}
                          </td>

                          <td className="whitespace-nowrap px-5 py-4">
                            <span
                              className={`inline-flex rounded-full border px-3 py-1 text-xs font-medium ${status.color}`}
                            >
                              {status.label}
                            </span>
                          </td>

                          <td className="max-w-xs px-5 py-4 text-gray-500">
                            {record.note || "—"}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="p-12 text-center">
                <FileText
                  size={36}
                  className="mx-auto text-gray-300"
                />
                <p className="mt-4 font-medium text-gray-800">
                  سابقه‌ای برای نمایش وجود ندارد.
                </p>
                <p className="mt-2 text-sm text-gray-500">
                  هنوز جلسه‌ای برای این درس ثبت نشده است.
                </p>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
