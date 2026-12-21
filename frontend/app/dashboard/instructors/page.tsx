
"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  AlertCircle,
  GraduationCap,
  RefreshCw,
  Search,
  Users,
} from "lucide-react";
import { getInstructors, Instructor } from "@/lib/api";

export default function InstructorsPage() {
  const [instructors, setInstructors] = useState<Instructor[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");

  const loadInstructors = useCallback(async () => {
    try {
      setLoading(true);
      setError("");
      const data = await getInstructors();
      setInstructors(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "دریافت فهرست استادان با مشکل مواجه شد.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadInstructors();
  }, [loadInstructors]);

  const filteredInstructors = useMemo(() => {
    const query = search.trim().toLowerCase();

    if (!query) return instructors;

    return instructors.filter((instructor) =>
      [
        instructor.full_name,
        instructor.employee_number,
        instructor.email,
        instructor.academic_rank ?? "",
      ].some((value) => value.toLowerCase().includes(query)),
    );
  }, [instructors, search]);

  const departmentCount = useMemo(
    () => new Set(instructors.map((item) => item.department_id)).size,
    [instructors],
  );

  const academicRankCount = instructors.filter(
    (item) => item.academic_rank?.trim(),
  ).length;

  return (
    <div className="space-y-6" dir="rtl">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">
            مدیریت استادان
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            مشاهده و جست‌وجوی اطلاعات استادان دانشگاه
          </p>
        </div>

        <button
          onClick={loadInstructors}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-medium text-gray-600 transition hover:bg-gray-50 disabled:opacity-50"
        >
          <RefreshCw size={16} className={loading ? "animate-spin" : ""} />
          بروزرسانی
        </button>
      </div>

      {error && (
        <div className="flex items-center justify-between gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <div className="flex items-center gap-2">
            <AlertCircle size={18} />
            {error}
          </div>
          <button
            onClick={loadInstructors}
            className="font-semibold underline"
          >
            تلاش مجدد
          </button>
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <StatCard
          title="کل استادان"
          value={instructors.length}
          icon={<GraduationCap size={22} />}
          color="blue"
        />
        <StatCard
          title="دارای مرتبه علمی"
          value={academicRankCount}
          icon={<Users size={22} />}
          color="purple"
        />
        <StatCard
          title="گروه‌های آموزشی دارای استاد"
          value={departmentCount}
          icon={<Users size={22} />}
          color="green"
        />
      </div>

      <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
        <div className="mb-5 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="font-bold text-gray-800">فهرست استادان</h2>
            <p className="mt-1 text-xs text-gray-400">
              {filteredInstructors.length} استاد
            </p>
          </div>

          <div className="relative w-full sm:max-w-sm">
            <Search
              size={18}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400"
            />
            <input
              type="text"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="جست‌وجوی نام، شماره پرسنلی، ایمیل یا مرتبه علمی..."
              className="w-full rounded-xl border border-gray-200 bg-gray-50 py-2.5 pr-10 pl-4 text-sm outline-none transition focus:border-blue-400 focus:bg-white"
            />
          </div>
        </div>

        {loading && instructors.length === 0 ? (
          <div className="py-12 text-center text-sm text-gray-400">
            در حال دریافت اطلاعات استادان...
          </div>
        ) : !error && filteredInstructors.length === 0 ? (
          <div className="py-12 text-center text-sm text-gray-400">
            {search
              ? "استادی با این مشخصات پیدا نشد."
              : "هنوز اطلاعاتی برای استادان ثبت نشده است."}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[750px] text-right text-sm">
              <thead>
                <tr className="border-b border-gray-100 text-xs text-gray-400">
                  <th className="px-4 py-4 font-medium">شماره پرسنلی</th>
                  <th className="px-4 py-4 font-medium">نام استاد</th>
                  <th className="px-4 py-4 font-medium">ایمیل</th>
                  <th className="px-4 py-4 font-medium">مرتبه علمی</th>
                  <th className="px-4 py-4 font-medium">تاریخ استخدام</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {filteredInstructors.map((instructor) => (
                  <tr
                    key={instructor.id}
                    className="transition hover:bg-gray-50"
                  >
                    <td className="px-4 py-4 font-medium text-gray-700">
                      {instructor.employee_number}
                    </td>
                    <td className="px-4 py-4 font-semibold text-gray-800">
                      {instructor.full_name}
                    </td>
                    <td className="px-4 py-4 text-gray-500">
                      {instructor.email}
                    </td>
                    <td className="px-4 py-4 text-gray-600">
                      {instructor.academic_rank || "—"}
                    </td>
                    <td className="px-4 py-4 text-gray-600">
                      {instructor.hired_at || "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

function StatCard({
  title,
  value,
  icon,
  color,
}: {
  title: string;
  value: number;
  icon: React.ReactNode;
  color: "blue" | "purple" | "green";
}) {
  const colors = {
    blue: "bg-blue-50 text-blue-600",
    purple: "bg-purple-50 text-purple-600",
    green: "bg-green-50 text-green-600",
  };

  return (
    <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <p className="text-sm text-gray-500">{title}</p>
        <div className={`rounded-xl p-3 ${colors[color]}`}>{icon}</div>
      </div>
      <p className="mt-4 text-3xl font-bold text-gray-800">{value}</p>
    </div>
  );
}
