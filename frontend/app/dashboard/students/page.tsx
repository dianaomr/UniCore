
"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  GraduationCap,
  Search,
  Users,
  RefreshCw,
  UserCheck,
  CalendarDays,
} from "lucide-react";

import { Student, getStudents } from "@/lib/api";

export default function StudentsPage() {
  const [students, setStudents] = useState<Student[]>([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("همه");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reload, setReload] = useState(0);

  const loadStudents = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getStudents();
      setStudents(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "دریافت اطلاعات دانشجویان ناموفق بود.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadStudents();
  }, [loadStudents, reload]);

  const filteredStudents = useMemo(() => {
    const searchValue = search.trim().toLowerCase();

    return students.filter((student) => {
      const matchesSearch =
        student.full_name.toLowerCase().includes(searchValue) ||
        student.student_number.toLowerCase().includes(searchValue) ||
        student.email.toLowerCase().includes(searchValue);

      const matchesStatus =
        statusFilter === "همه" ||
        (statusFilter === "فعال" && student.status === "active") ||
        (statusFilter === "غیرفعال" && student.status !== "active");

      return matchesSearch && matchesStatus;
    });
  }, [students, search, statusFilter]);

  const activeStudents = students.filter(
    (student) => student.status === "active",
  );

  return (
    <div className="p-5 md:p-9">
      <div className="mb-8">
        <h1 className="text-2xl font-bold">مدیریت دانشجویان</h1>
        <p className="mt-2 text-sm text-gray-400">
          مشاهده فهرست دانشجویان و اطلاعات آموزشی آن‌ها
        </p>
      </div>

      <div className="mb-6 grid gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-[var(--border)] bg-white p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500">کل دانشجویان</span>
            <Users className="text-blue-600" size={21} />
          </div>
          <p className="mt-4 text-2xl font-bold">
            {loading ? "..." : students.length}
          </p>
        </div>

        <div className="rounded-2xl border border-[var(--border)] bg-white p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500">دانشجویان فعال</span>
            <UserCheck className="text-blue-600" size={21} />
          </div>
          <p className="mt-4 text-2xl font-bold">
            {loading ? "..." : activeStudents.length}
          </p>
        </div>

        <div className="rounded-2xl border border-[var(--border)] bg-white p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500">سال‌های ورود ثبت‌شده</span>
            <CalendarDays className="text-blue-600" size={21} />
          </div>
          <p className="mt-4 text-2xl font-bold">
            {loading
              ? "..."
              : new Set(students.map((student) => student.entry_year)).size}
          </p>
        </div>
      </div>

      <div className="rounded-2xl border border-[var(--border)] bg-white">
        <div className="flex flex-col gap-4 border-b border-[var(--border)] p-5 md:flex-row md:items-center md:justify-between">
          <div>
            <h2 className="font-bold">فهرست دانشجویان</h2>
            <p className="mt-1 text-xs text-gray-400">
              {loading
                ? "در حال دریافت اطلاعات..."
                : `${filteredStudents.length} دانشجو یافت شد`}
            </p>
          </div>

          <div className="flex flex-col gap-3 sm:flex-row">
            <div className="flex items-center gap-2 rounded-xl border border-[var(--border)] px-3 py-2.5">
              <Search size={18} className="text-gray-400" />
              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="نام، شماره دانشجویی یا ایمیل..."
                className="w-full bg-transparent text-sm outline-none sm:w-60"
              />
            </div>

            <select
              value={statusFilter}
              onChange={(event) => setStatusFilter(event.target.value)}
              className="rounded-xl border border-[var(--border)] bg-white px-3 py-2.5 text-sm outline-none"
            >
              <option>همه</option>
              <option>فعال</option>
              <option>غیرفعال</option>
            </select>

            <button
              type="button"
              onClick={() => setReload((value) => value + 1)}
              disabled={loading}
              className="flex items-center justify-center gap-2 rounded-xl border border-[var(--border)] px-3 py-2.5 text-sm transition hover:bg-gray-50 disabled:opacity-50"
            >
              <RefreshCw size={16} />
              بروزرسانی
            </button>
          </div>
        </div>

        {error && (
          <div className="m-5 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            <p>{error}</p>
            <button
              type="button"
              onClick={() => setReload((value) => value + 1)}
              className="mt-3 font-medium underline"
            >
              تلاش مجدد
            </button>
          </div>
        )}

        <div className="overflow-x-auto">
          <table className="w-full min-w-[850px] text-right text-sm">
            <thead className="bg-gray-50 text-gray-500">
              <tr>
                <th className="px-5 py-4 font-medium">شماره دانشجویی</th>
                <th className="px-5 py-4 font-medium">نام و نام خانوادگی</th>
                <th className="px-5 py-4 font-medium">ایمیل</th>
                <th className="px-5 py-4 font-medium">سال ورود</th>
                <th className="px-5 py-4 font-medium">وضعیت</th>
              </tr>
            </thead>

            <tbody>
              {loading ? (
                <tr>
                  <td colSpan={5} className="px-5 py-12 text-center text-gray-400">
                    <GraduationCap className="mx-auto mb-2" size={25} />
                    در حال دریافت فهرست دانشجویان...
                  </td>
                </tr>
              ) : !error && filteredStudents.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-5 py-12 text-center text-gray-400">
                    دانشجویی با این مشخصات پیدا نشد.
                  </td>
                </tr>
              ) : (
                filteredStudents.map((student) => (
                  <tr
                    key={student.id}
                    className="border-t border-[var(--border)] transition hover:bg-gray-50"
                  >
                    <td className="px-5 py-4 font-medium text-[#3659d9]">
                      {student.student_number}
                    </td>

                    <td className="px-5 py-4 font-medium">
                      {student.full_name}
                    </td>

                    <td className="px-5 py-4 text-gray-500" dir="ltr">
                      {student.email}
                    </td>

                    <td className="px-5 py-4">{student.entry_year}</td>

                    <td className="px-5 py-4">
                      <span
                        className={`rounded-lg px-3 py-1.5 text-xs ${
                          student.status === "active"
                            ? "bg-green-50 text-green-700"
                            : "bg-gray-100 text-gray-500"
                        }`}
                      >
                        {student.status === "active" ? "فعال" : "غیرفعال"}
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
