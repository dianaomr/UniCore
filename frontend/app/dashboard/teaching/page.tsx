
"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  BookOpen,
  CalendarDays,
  GraduationCap,
  MapPin,
  RefreshCw,
  Search,
  Users,
  Wifi,
} from "lucide-react";
import {
  CourseSection,
  getMyCourseSections,
} from "@/lib/api";

export default function TeachingPage() {
  const [sections, setSections] = useState<CourseSection[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");

  const loadSections = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getMyCourseSections();
      setSections(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "دریافت گروه‌های درسی با مشکل مواجه شد.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSections();
  }, [loadSections]);

  const filteredSections = useMemo(() => {
    const query = search.trim().toLowerCase();

    if (!query) return sections;

    return sections.filter((section) =>
      [
        section.course_code,
        section.course_title,
        section.section_code,
        section.term_code,
        section.location,
        section.delivery_mode,
        section.status,
      ]
        .filter(Boolean)
        .some((value) => String(value).toLowerCase().includes(query)),
    );
  }, [sections, search]);

  const totalCapacity = sections.reduce(
    (total, section) => total + Number(section.capacity || 0),
    0,
  );

  const uniqueCourses = new Set(
    sections.map((section) => section.course_id),
  ).size;

  return (
    <div className="space-y-8" dir="rtl">
      {/* Header */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <div className="flex items-center gap-2">
            <GraduationCap className="text-blue-600" size={25} />
            <h1 className="text-2xl font-bold text-gray-800">
              کلاس‌های من
            </h1>
          </div>

          <p className="mt-2 text-sm text-gray-500">
            مدیریت و مشاهده گروه‌های درسی اختصاص‌یافته به شما
          </p>
        </div>

        <button
          onClick={loadSections}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-medium text-gray-600 transition hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <RefreshCw
            size={17}
            className={loading ? "animate-spin" : ""}
          />
          بروزرسانی
        </button>
      </div>

      {/* Statistics */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <StatCard
          title="تعداد گروه‌های درسی"
          value={sections.length}
          icon={<BookOpen size={22} />}
          color="blue"
          loading={loading}
        />

        <StatCard
          title="تعداد دروس اختصاص‌یافته"
          value={uniqueCourses}
          icon={<GraduationCap size={22} />}
          color="purple"
          loading={loading}
        />

        <StatCard
          title="مجموع ظرفیت گروه‌ها"
          value={totalCapacity}
          icon={<Users size={22} />}
          color="green"
          loading={loading}
        />
      </div>

      {/* Sections */}
      <section className="space-y-5">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <h2 className="text-lg font-bold text-gray-800">
              فهرست گروه‌های درسی
            </h2>
            <p className="mt-1 text-sm text-gray-400">
              {loading
                ? "در حال دریافت اطلاعات..."
                : `${filteredSections.length} گروه از ${sections.length} گروه`}
            </p>
          </div>

          <div className="relative w-full sm:max-w-xs">
            <Search
              size={18}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400"
            />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="جستجوی نام یا کد درس..."
              className="w-full rounded-xl border border-gray-200 bg-white py-2.5 pr-10 pl-4 text-sm text-gray-700 outline-none transition placeholder:text-gray-400 focus:border-blue-400 focus:ring-2 focus:ring-blue-50"
            />
          </div>
        </div>

        {loading ? (
          <div className="flex flex-col items-center justify-center rounded-2xl border border-gray-100 bg-white p-12">
            <RefreshCw className="mb-3 animate-spin text-blue-500" size={28} />
            <p className="text-sm text-gray-500">
              در حال دریافت گروه‌های درسی...
            </p>
          </div>
        ) : error ? (
          <div className="rounded-2xl border border-red-100 bg-red-50 p-8 text-center">
            <p className="text-sm text-red-600">{error}</p>
            <button
              onClick={loadSections}
              className="mt-4 rounded-xl bg-red-600 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-red-700"
            >
              تلاش مجدد
            </button>
          </div>
        ) : sections.length === 0 ? (
          <div className="rounded-2xl border border-gray-100 bg-white p-12 text-center">
            <BookOpen className="mx-auto mb-4 text-gray-300" size={42} />
            <p className="font-semibold text-gray-700">
              گروه درسی‌ای برای شما ثبت نشده است.
            </p>
            <p className="mt-2 text-sm text-gray-400">
              پس از تخصیص گروه درسی، اطلاعات آن در این قسمت نمایش داده می‌شود.
            </p>
          </div>
        ) : filteredSections.length === 0 ? (
          <div className="rounded-2xl border border-gray-100 bg-white p-10 text-center">
            <Search className="mx-auto mb-3 text-gray-300" size={34} />
            <p className="font-medium text-gray-700">
              نتیجه‌ای پیدا نشد.
            </p>
            <p className="mt-2 text-sm text-gray-400">
              عبارت جستجو را تغییر دهید.
            </p>
            <button
              onClick={() => setSearch("")}
              className="mt-4 text-sm font-medium text-blue-600 hover:text-blue-700"
            >
              پاک کردن جستجو
            </button>
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
            {filteredSections.map((section) => (
              <article
                key={section.id}
                className="group rounded-2xl border border-gray-100 bg-white p-5 shadow-sm transition duration-200 hover:-translate-y-1 hover:border-blue-100 hover:shadow-md"
              >
                {/* Course Header */}
                <div className="mb-5 flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-xs font-semibold tracking-wide text-blue-600">
                      {section.course_code}
                    </p>

                    <h3 className="mt-2 line-clamp-2 text-lg font-bold leading-7 text-gray-800">
                      {section.course_title}
                    </h3>
                  </div>

                  <span className="shrink-0 rounded-lg bg-blue-50 px-3 py-2 text-xs font-bold text-blue-700">
                    گروه {section.section_code}
                  </span>
                </div>

                {/* Course Details */}
                <div className="space-y-4 border-t border-gray-100 pt-4">
                  <InfoRow
                    icon={<CalendarDays size={17} />}
                    label="نیمسال تحصیلی"
                    value={section.term_code}
                  />

                  <InfoRow
                    icon={<Users size={17} />}
                    label="ظرفیت کلاس"
                    value={`${section.capacity} نفر`}
                  />

                  <InfoRow
                    icon={<MapPin size={17} />}
                    label="محل برگزاری"
                    value={section.location || "تعیین نشده"}
                  />

                  <InfoRow
                    icon={<Wifi size={17} />}
                    label="شیوه برگزاری"
                    value={section.delivery_mode || "تعیین نشده"}
                  />
                </div>

                {/* Footer */}
                <div className="mt-5 flex items-center justify-between border-t border-gray-100 pt-4">
                  <span className="text-xs text-gray-400">
                    وضعیت گروه
                  </span>

                  <span className="rounded-full bg-green-50 px-3 py-1.5 text-xs font-semibold text-green-700">
                    {section.status}
                  </span>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

function StatCard({
  title,
  value,
  icon,
  color,
  loading,
}: {
  title: string;
  value: number;
  icon: React.ReactNode;
  color: "blue" | "purple" | "green";
  loading: boolean;
}) {
  const styles = {
    blue: "bg-blue-50 text-blue-600",
    purple: "bg-purple-50 text-purple-600",
    green: "bg-green-50 text-green-600",
  };

  return (
    <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <p className="text-sm text-gray-500">{title}</p>
        <div className={`rounded-xl p-2.5 ${styles[color]}`}>
          {icon}
        </div>
      </div>

      <p className="mt-4 text-3xl font-bold tabular-nums text-gray-800">
        {loading ? "..." : value.toLocaleString("fa-IR")}
      </p>
    </div>
  );
}

function InfoRow({
  icon,
  label,
  value,
}: {
  icon: React.ReactNode;
  label: string;
  value: string | number;
}) {
  return (
    <div className="flex items-center justify-between gap-3 text-sm">
      <div className="flex shrink-0 items-center gap-2 text-gray-400">
        {icon}
        <span>{label}</span>
      </div>

      <span className="truncate font-medium text-gray-700">
        {value}
      </span>
    </div>
  );
}
