
"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  BookOpen,
  Search,
  Filter,
  Clock,
  GraduationCap,
  RefreshCw,
} from "lucide-react";

import { Course, getCourses } from "@/lib/api";

export default function CoursesPage() {
  const [courses, setCourses] = useState<Course[]>([]);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("همه");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reload, setReload] = useState(0);

  const loadCourses = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getCourses();
      setCourses(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "دریافت اطلاعات دروس ناموفق بود.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadCourses();
  }, [loadCourses, reload]);

  const filteredCourses = useMemo(() => {
    return courses.filter((course) => {
      const searchValue = search.trim().toLowerCase();

      const matchesSearch =
        course.title_fa.toLowerCase().includes(searchValue) ||
        course.title_en.toLowerCase().includes(searchValue) ||
        course.course_code.toLowerCase().includes(searchValue);

      const matchesFilter =
        filter === "همه" ||
        (filter === "فعال" && course.is_active) ||
        (filter === "غیرفعال" && !course.is_active);

      return matchesSearch && matchesFilter;
    });
  }, [courses, search, filter]);

  const activeCourses = courses.filter((course) => course.is_active);

  const totalCredits = activeCourses.reduce(
    (sum, course) => sum + course.credits,
    0,
  );

  return (
    <div className="p-5 md:p-9">
      <div className="mb-8">
        <h1 className="text-2xl font-bold">مدیریت دروس</h1>
        <p className="mt-2 text-sm text-gray-400">
          مشاهده و مدیریت دروس ارائه‌شده در دانشگاه
        </p>
      </div>

      <div className="mb-6 grid gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-[var(--border)] bg-white p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500">کل دروس</span>
            <BookOpen className="text-blue-600" size={21} />
          </div>
          <p className="mt-4 text-2xl font-bold">
            {loading ? "..." : courses.length}
          </p>
        </div>

        <div className="rounded-2xl border border-[var(--border)] bg-white p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500">دروس فعال</span>
            <GraduationCap className="text-blue-600" size={21} />
          </div>
          <p className="mt-4 text-2xl font-bold">
            {loading ? "..." : activeCourses.length}
          </p>
        </div>

        <div className="rounded-2xl border border-[var(--border)] bg-white p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500">
              مجموع واحدهای دروس فعال
            </span>
            <Clock className="text-blue-600" size={21} />
          </div>
          <p className="mt-4 text-2xl font-bold">
            {loading ? "..." : totalCredits}
          </p>
        </div>
      </div>

      <div className="rounded-2xl border border-[var(--border)] bg-white">
        <div className="flex flex-col gap-4 border-b border-[var(--border)] p-5 md:flex-row md:items-center md:justify-between">
          <div>
            <h2 className="font-bold">فهرست دروس</h2>
            <p className="mt-1 text-xs text-gray-400">
              {loading ? "در حال دریافت اطلاعات..." : `${filteredCourses.length} درس یافت شد`}
            </p>
          </div>

          <div className="flex flex-col gap-3 sm:flex-row">
            <div className="flex items-center gap-2 rounded-xl border border-[var(--border)] px-3 py-2.5">
              <Search size={18} className="text-gray-400" />
              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="جست‌وجوی نام یا کد درس..."
                className="w-full bg-transparent text-sm outline-none sm:w-56"
              />
            </div>

            <div className="flex items-center gap-2 rounded-xl border border-[var(--border)] px-3 py-2.5">
              <Filter size={17} className="text-gray-400" />
              <select
                value={filter}
                onChange={(event) => setFilter(event.target.value)}
                className="bg-transparent text-sm outline-none"
              >
                <option>همه</option>
                <option>فعال</option>
                <option>غیرفعال</option>
              </select>
            </div>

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
          <table className="w-full min-w-[750px] text-right text-sm">
            <thead className="bg-gray-50 text-gray-500">
              <tr>
                <th className="px-5 py-4 font-medium">کد درس</th>
                <th className="px-5 py-4 font-medium">نام درس</th>
                <th className="px-5 py-4 font-medium">گروه آموزشی</th>
                <th className="px-5 py-4 font-medium">واحد</th>
                <th className="px-5 py-4 font-medium">وضعیت</th>
              </tr>
            </thead>

            <tbody>
              {loading ? (
                <tr>
                  <td
                    colSpan={5}
                    className="px-5 py-12 text-center text-gray-400"
                  >
                    در حال دریافت فهرست دروس...
                  </td>
                </tr>
              ) : !error && filteredCourses.length === 0 ? (
                <tr>
                  <td
                    colSpan={5}
                    className="px-5 py-12 text-center text-gray-400"
                  >
                    درسی با این مشخصات پیدا نشد.
                  </td>
                </tr>
              ) : (
                filteredCourses.map((course) => (
                  <tr
                    key={course.id}
                    className="border-t border-[var(--border)] transition hover:bg-gray-50"
                  >
                    <td className="px-5 py-4 font-medium text-[#3659d9]">
                      {course.course_code}
                    </td>

                    <td className="px-5 py-4 font-medium">
                      <div>{course.title_fa}</div>
                      <div className="mt-1 text-xs text-gray-400" dir="ltr">
                        {course.title_en}
                      </div>
                    </td>

                    <td className="px-5 py-4 text-gray-500">
                        {course.department_name}
                    </td>

                    <td className="px-5 py-4">{course.credits}</td>

                    <td className="px-5 py-4">
                      <span
                        className={`rounded-lg px-3 py-1.5 text-xs ${
                          course.is_active
                            ? "bg-green-50 text-green-700"
                            : "bg-gray-100 text-gray-500"
                        }`}
                      >
                        {course.is_active ? "فعال" : "غیرفعال"}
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

